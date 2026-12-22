using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using Effects;
using Game;
using Helpers;
using UnityEngine;

namespace CaptiveScottTie
{
    // Spawns the procedural yard scenery (green oak & creosote tie stacks, heavy-timber tie
    // canopies, yellow wheel loader, and vintage gooseneck yard light poles) under a
    // WorldTransformer-registered root so children use game coordinates directly.
    // Once the Sylva terrain tile is loaded, each prop snaps cleanly onto the exact ground height.
    // All yard pole and canopy lamps switch ON at dusk and OFF at dawn via ClockDriver.
    internal sealed class YardScenery : MonoBehaviour
    {
        private readonly struct Placement
        {
            public readonly string Model;
            public readonly Vector3 Pos;
            public readonly float Yaw;
            public readonly float Pitch;

            public Placement(string model, Vector3 pos, float yaw, float pitch = 0f)
            {
                Model = model;
                Pos = pos;
                Yaw = yaw;
                Pitch = pitch;
            }
        }

        private sealed class ManagedLight
        {
            public readonly List<Light> Spots = new List<Light>();
            public Material BulbMat;
            public Color BulbPeak;
            public float PeakIntensity;
            public float LightLevelOffset;
            public bool IsOn;
            public float Level;
        }

        private static readonly Vector3 PlantCenter = new Vector3(23640f, 614.25f, -965f);
        private static readonly float[] CanopyLampZ = { -12f, -4f, 4f, 12f };
        private static readonly Color TungstenColor = new Color(1.0f, 0.84f, 0.54f);

        private Transform _root;
        private Material _template;
        private int _layer;
        private readonly Dictionary<string, ObjMesh> _meshes = new Dictionary<string, ObjMesh>();
        private readonly Dictionary<string, Material> _materials = new Dictionary<string, Material>();
        private readonly List<(Transform tr, Vector3 gamePos)> _spawned = new List<(Transform, Vector3)>();
        private readonly List<ManagedLight> _lights = new List<ManagedLight>();
        private readonly List<IDisposable> _clockHandles = new List<IDisposable>();
        private bool _built;
        private bool _snapped;
        private bool _subscribedClock;
        private float _nextSetupCheck;
        private float _nextFallbackCheck;

        private void Start()
        {
            var go = new GameObject("CaptiveScottTie Scenery Root");
            go.transform.position = Vector3.zero;
            if (WorldTransformer.TryGetShared(out WorldTransformer wt) && wt != null)
                wt.AddObjectToMove(go.transform);
            else
                go.transform.position = WorldTransformer.GameToWorld(Vector3.zero);
            _root = go.transform;
        }

        private void OnDestroy()
        {
            for (int i = 0; i < _clockHandles.Count; i++)
                _clockHandles[i]?.Dispose();
            _clockHandles.Clear();
            _subscribedClock = false;

            for (int i = 0; i < _lights.Count; i++)
                if (_lights[i].BulbMat != null)
                    Destroy(_lights[i].BulbMat);
            _lights.Clear();

            if (_root != null)
            {
                if (WorldTransformer.TryGetShared(out WorldTransformer wt) && wt != null)
                    wt.RemoveObjectToMove(_root);
                Destroy(_root.gameObject);
                _root = null;
            }
            foreach (Material m in _materials.Values)
                if (m != null)
                    Destroy(m);
            _materials.Clear();
            foreach (ObjMesh om in _meshes.Values)
                if (om?.Mesh != null)
                    Destroy(om.Mesh);
            _meshes.Clear();
            _spawned.Clear();
        }

        private void Update()
        {
            try
            {
                if (!_built || !_snapped)
                {
                    if (Time.unscaledTime >= _nextSetupCheck)
                    {
                        _nextSetupCheck = Time.unscaledTime + 1.0f;
                        if (!_built)
                        {
                            if (!FindTemplate())
                                return;
                            BuildAll();
                            _built = true;
                            TrySubscribeClockDriver(snapImmediate: true);
                        }
                        if (!_snapped && TrySnapToTerrain())
                            _snapped = true;
                    }
                }

                if (_built && _lights.Count > 0)
                    UpdateLights(Mathf.Min(Time.deltaTime, 0.1f));
            }
            catch (Exception e)
            {
                ModEntry.Log?.Warning("Captive Scott Tie: scenery update failed: " + e.Message);
            }
        }

        private bool FindTemplate()
        {
            if (_template != null)
                return true;
            foreach (PropInstance prop in FindObjectsByType<PropInstance>(FindObjectsSortMode.None))
            {
                if (prop == null)
                    continue;
                foreach (MeshRenderer r in prop.GetComponentsInChildren<MeshRenderer>(true))
                {
                    Material m = r != null ? r.sharedMaterial : null;
                    if (m == null || m.shader == null || !(m.HasProperty("_BaseColor") || m.HasProperty("_Color")))
                        continue;
                    string s = m.shader.name;
                    if (s.Contains("Unlit") || s.Contains("Terrain") || s.Contains("Water") || s.Contains("Tree") || s.Contains("Foliage"))
                        continue;
                    _template = m;
                    _layer = r.gameObject.layer;
                    return true;
                }
            }
            return false;
        }

        private Material CreateBaseMaterial(string name, Color c, float smooth, float metal)
        {
            var m = new Material(_template) { name = "CaptiveScottTie " + name };
            m.DisableKeyword("_PAINTMAP_ENABLE");
            m.DisableKeyword("_METALLICSPECGLOSSMAP");
            m.DisableKeyword("_SPECGLOSSMAP");
            m.DisableKeyword("_NORMALMAP");
            m.DisableKeyword("_EMISSION");
            foreach (int id in m.GetTexturePropertyNameIDs())
                m.SetTexture(id, null);

            if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", c);
            if (m.HasProperty("_Color")) m.SetColor("_Color", c);
            if (m.HasProperty("_Smoothness")) m.SetFloat("_Smoothness", smooth);
            if (m.HasProperty("_Glossiness")) m.SetFloat("_Glossiness", smooth);
            if (m.HasProperty("_Metallic")) m.SetFloat("_Metallic", metal);
            return m;
        }

        private Material CreateEmissiveBulbMaterial(string name)
        {
            Material m = CreateBaseMaterial(name, new Color(0.92f, 0.88f, 0.78f), 0.82f, 0.0f);
            m.EnableKeyword("_EMISSION");
            if (m.HasProperty("_EmissionColor"))
                m.SetColor("_EmissionColor", Color.black);
            return m;
        }

        private Material GetMaterial(string name)
        {
            if (_materials.TryGetValue(name, out Material m) && m != null)
                return m;

            (Color c, float smooth, float metal) = name switch
            {
                "tie_oak_a"      => (new Color(0.56f, 0.44f, 0.30f), 0.08f, 0.00f),
                "tie_oak_b"      => (new Color(0.46f, 0.35f, 0.23f), 0.08f, 0.00f),
                "tie_creo_a"     => (new Color(0.15f, 0.11f, 0.09f), 0.14f, 0.00f),
                "tie_creo_b"     => (new Color(0.10f, 0.08f, 0.07f), 0.16f, 0.00f),
                "crossing_wood"  => (new Color(0.22f, 0.18f, 0.14f), 0.12f, 0.00f),
                "sign_white"     => (new Color(0.92f, 0.91f, 0.87f), 0.18f, 0.00f),
                "band_iron"      => (new Color(0.24f, 0.24f, 0.25f), 0.35f, 0.55f),
                "canopy_timber"  => (new Color(0.24f, 0.18f, 0.13f), 0.10f, 0.00f),
                "canopy_roof"    => (new Color(0.22f, 0.23f, 0.24f), 0.28f, 0.45f),
                "concrete"       => (new Color(0.56f, 0.55f, 0.52f), 0.08f, 0.00f),
                "shade_green"    => (new Color(0.11f, 0.28f, 0.16f), 0.55f, 0.15f),
                "loader_yellow"  => (new Color(0.84f, 0.62f, 0.10f), 0.32f, 0.15f),
                "dark"           => (new Color(0.10f, 0.10f, 0.11f), 0.22f, 0.35f),
                "rubber"         => (new Color(0.06f, 0.06f, 0.06f), 0.10f, 0.00f),
                "chrome"         => (new Color(0.80f, 0.82f, 0.84f), 0.85f, 0.90f),
                "lamp_headlight" => (new Color(0.92f, 0.90f, 0.78f), 0.80f, 0.05f),
                _                => (Color.gray, 0.15f, 0.00f),
            };

            m = CreateBaseMaterial(name, c, smooth, metal);
            _materials[name] = m;
            return m;
        }

        private ObjMesh GetMesh(string modelName)
        {
            if (_meshes.TryGetValue(modelName, out ObjMesh om))
                return om;
            string path = Path.Combine(ModEntry.Dir ?? "", "Models", modelName + ".obj");
            if (!File.Exists(path))
            {
                ModEntry.Log?.Warning("Captive Scott Tie: missing model " + path);
                return null;
            }
            om = ObjMesh.Read(path, "CaptiveScottTie_" + modelName);
            _meshes[modelName] = om;
            return om;
        }

        private void BuildAll()
        {
            string listPath = Path.Combine(ModEntry.Dir ?? "", "Data", "YardScenery.txt");
            if (!File.Exists(listPath))
            {
                ModEntry.Log?.Warning("Captive Scott Tie: missing " + listPath);
                return;
            }

            var placements = new List<Placement>();
            foreach (string raw in File.ReadLines(listPath))
            {
                string line = raw.Trim();
                if (line.Length == 0 || line[0] == '#')
                    continue;
                string[] parts = line.Split(new[] { ' ', '\t' }, StringSplitOptions.RemoveEmptyEntries);
                if (parts.Length < 5)
                    continue;
                float x = float.Parse(parts[1], CultureInfo.InvariantCulture);
                float y = float.Parse(parts[2], CultureInfo.InvariantCulture);
                float z = float.Parse(parts[3], CultureInfo.InvariantCulture);
                float yaw = float.Parse(parts[4], CultureInfo.InvariantCulture);
                float pitch = parts.Length >= 6 ? float.Parse(parts[5], CultureInfo.InvariantCulture) : 0f;
                placements.Add(new Placement(parts[0], new Vector3(x, y, z), yaw, pitch));
            }

            int idx = 0;
            foreach (Placement p in placements)
            {
                ObjMesh om = GetMesh(p.Model);
                if (om == null)
                    continue;
                var go = new GameObject($"{p.Model}_{idx++}") { layer = _layer };
                go.transform.SetParent(_root, false);
                go.transform.localPosition = p.Pos;
                go.transform.localRotation = Quaternion.Euler(p.Pitch, p.Yaw, 0f);
                go.AddComponent<MeshFilter>().sharedMesh = om.Mesh;
                var mr = go.AddComponent<MeshRenderer>();

                if (p.Model == "yard-light-pole")
                {
                    Material bulbMat = CreateEmissiveBulbMaterial("lamp_yard_" + idx);
                    mr.sharedMaterials = BuildMaterialArray(om, "lamp_yard", bulbMat);
                    AttachPoleLight(go.transform, bulbMat, _lights.Count);
                }
                else if (p.Model == "tie-canopy")
                {
                    Material bulbMat = CreateEmissiveBulbMaterial("lamp_warm_" + idx);
                    mr.sharedMaterials = BuildMaterialArray(om, "lamp_warm", bulbMat);
                    AttachCanopyLights(go.transform, bulbMat, _lights.Count);
                }
                else
                {
                    mr.sharedMaterials = BuildMaterialArray(om, null, null);
                }

                // Grade crossing stays locked to the exact track railhead elevation & pitch.
                if (p.Model != "grade-crossing")
                    _spawned.Add((go.transform, p.Pos));
            }
            ModEntry.Log?.Info($"Captive Scott Tie: placed {_spawned.Count} yard scenery props ({_lights.Count} dusk-to-dawn light circuits).");
        }

        private Material[] BuildMaterialArray(ObjMesh om, string bulbSlotName, Material bulbMat)
        {
            var mats = new Material[om.Materials.Count];
            for (int i = 0; i < mats.Length; i++)
            {
                string mn = om.Materials[i];
                mats[i] = (bulbMat != null && mn == bulbSlotName) ? bulbMat : GetMaterial(mn);
            }
            return mats;
        }

        private void AttachPoleLight(Transform pole, Material bulbMat, int order)
        {
            var lightGo = new GameObject("Spot") { layer = _layer };
            lightGo.transform.SetParent(pole, false);
            lightGo.transform.localPosition = new Vector3(0f, 7.02f, 1.35f);
            lightGo.transform.localRotation = Quaternion.Euler(84f, 0f, 0f);

            var spot = lightGo.AddComponent<Light>();
            spot.type = LightType.Spot;
            spot.color = TungstenColor;
            spot.range = 26f;
            spot.spotAngle = 108f;
            spot.innerSpotAngle = 58f;
            spot.intensity = 0f;
            spot.shadows = LightShadows.None;
            spot.enabled = false;

            float offset = (((order * 37) % 10) - 4.5f) * 0.004f;
            var ml = new ManagedLight
            {
                BulbMat = bulbMat,
                BulbPeak = new Color(24f, 19.5f, 10.5f),
                PeakIntensity = 22.0f,
                LightLevelOffset = offset,
            };
            ml.Spots.Add(spot);
            _lights.Add(ml);
        }

        private void AttachCanopyLights(Transform canopy, Material bulbMat, int order)
        {
            float offset = (((order * 23) % 7) - 3.0f) * 0.004f;
            var ml = new ManagedLight
            {
                BulbMat = bulbMat,
                BulbPeak = new Color(19f, 14.5f, 6.8f),
                PeakIntensity = 9.5f,
                LightLevelOffset = offset,
            };

            for (int i = 0; i < CanopyLampZ.Length; i++)
            {
                var lightGo = new GameObject("CanopySpot_" + i) { layer = _layer };
                lightGo.transform.SetParent(canopy, false);
                lightGo.transform.localPosition = new Vector3(0f, 2.98f, CanopyLampZ[i]);
                lightGo.transform.localRotation = Quaternion.Euler(90f, 0f, 0f);

                var spot = lightGo.AddComponent<Light>();
                spot.type = LightType.Spot;
                spot.color = TungstenColor;
                spot.range = 15f;
                spot.spotAngle = 115f;
                spot.innerSpotAngle = 65f;
                spot.intensity = 0f;
                spot.shadows = LightShadows.None;
                spot.enabled = false;
                ml.Spots.Add(spot);
            }
            _lights.Add(ml);
        }

        private void TrySubscribeClockDriver(bool snapImmediate)
        {
            ClockDriver drv = ClockDriver.Instance;
            if (drv == null)
            {
                ApplyTimeFallback(snapImmediate);
                return;
            }

            _subscribedClock = true;
            for (int i = 0; i < _lights.Count; i++)
            {
                ManagedLight ml = _lights[i];
                float onBelow = 0.70f + ml.LightLevelOffset;
                float offAbove = 0.80f + ml.LightLevelOffset;
                _clockHandles.Add(drv.ScheduleByLightLevel(onBelow, offAbove, 0.0005f, on =>
                {
                    ml.IsOn = on;
                }));
                if (snapImmediate)
                {
                    ml.Level = ml.IsOn ? 1f : 0f;
                    ApplyLight(ml);
                }
            }
        }

        private void ApplyTimeFallback(bool snapImmediate)
        {
            float hour = 12f;
            try { hour = TimeWeather.Now.Hours; }
            catch { }
            bool dark = hour >= 19.25f || hour < 5.75f;
            for (int i = 0; i < _lights.Count; i++)
            {
                ManagedLight ml = _lights[i];
                ml.IsOn = dark;
                if (snapImmediate)
                {
                    ml.Level = ml.IsOn ? 1f : 0f;
                    ApplyLight(ml);
                }
            }
        }

        private void UpdateLights(float dt)
        {
            if (!_subscribedClock)
            {
                TrySubscribeClockDriver(snapImmediate: false);
                if (!_subscribedClock && Time.unscaledTime >= _nextFallbackCheck)
                {
                    _nextFallbackCheck = Time.unscaledTime + 1.0f;
                    ApplyTimeFallback(snapImmediate: false);
                }
            }

            bool inRange = true;
            Camera cam = Camera.main;
            if (cam != null)
            {
                Vector3 centerWorld = WorldTransformer.GameToWorld(PlantCenter);
                inRange = (cam.transform.position - centerWorld).sqrMagnitude < 650f * 650f;
            }

            for (int i = 0; i < _lights.Count; i++)
            {
                ManagedLight ml = _lights[i];
                float target = (ml.IsOn && inRange) ? 1f : 0f;
                if (Mathf.Abs(ml.Level - target) > 0.001f)
                {
                    ml.Level = Mathf.MoveTowards(ml.Level, target, dt * 0.85f);
                    ApplyLight(ml);
                }
            }
        }

        private static void ApplyLight(ManagedLight ml)
        {
            bool lit = ml.Level > 0.01f;
            for (int i = 0; i < ml.Spots.Count; i++)
            {
                Light s = ml.Spots[i];
                if (s == null)
                    continue;
                s.enabled = lit;
                s.intensity = ml.Level * ml.PeakIntensity;
            }
            if (ml.BulbMat != null && ml.BulbMat.HasProperty("_EmissionColor"))
                ml.BulbMat.SetColor("_EmissionColor", lit ? ml.BulbPeak * ml.Level : Color.black);
        }

        private bool TrySnapToTerrain()
        {
            if (_spawned.Count == 0)
                return true;

            Terrain[] terrains = Terrain.activeTerrains;
            if (terrains == null || terrains.Length == 0)
                return false;

            int snappedCount = 0;
            foreach (var (tr, gamePos) in _spawned)
            {
                if (tr == null)
                    continue;
                Vector3 w = WorldTransformer.GameToWorld(gamePos);
                if (TrySampleTerrain(terrains, ref w))
                {
                    tr.localPosition = WorldTransformer.WorldToGame(w);
                    snappedCount++;
                }
            }

            // Also ground our parked rr/small-dump-truck prop so its tires sit flush on terrain.
            foreach (PropInstance prop in FindObjectsByType<PropInstance>(FindObjectsSortMode.None))
            {
                if (prop == null || prop.identifier != "rr/small-dump-truck")
                    continue;
                Vector3 g = WorldTransformer.WorldToGame(prop.transform.position);
                if (Mathf.Abs(g.x - 23676f) > 25f || Mathf.Abs(g.z - (-933f)) > 25f)
                    continue;
                Vector3 w = prop.transform.position;
                if (TrySampleTerrain(terrains, ref w))
                    prop.transform.position = w;
            }

            return snappedCount == _spawned.Count;
        }

        private static bool TrySampleTerrain(Terrain[] terrains, ref Vector3 worldPos)
        {
            foreach (Terrain t in terrains)
            {
                if (t == null || t.terrainData == null)
                    continue;
                Vector3 o = t.GetPosition();
                Vector3 size = t.terrainData.size;
                if (worldPos.x < o.x || worldPos.z < o.z || worldPos.x > o.x + size.x || worldPos.z > o.z + size.z)
                    continue;
                float h = t.SampleHeight(worldPos) + o.y;
                if (h > worldPos.y - 3f && h < worldPos.y + 4f)
                    worldPos.y = h;
                return true;
            }
            return false;
        }
    }
}

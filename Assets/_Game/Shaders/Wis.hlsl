#ifndef WIS_INCLUDED
#define WIS_INCLUDED
// Shared by every world shader: light and fog per vertex, corners that snap to the pixel grid, textures that swim a little.
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

#define WIS_LIGHTS 24
#define WIS_SPOTS 4
int _WisLightCount;
float4 _WisLightPos[WIS_LIGHTS];     // xyz, range
float4 _WisLightCol[WIS_LIGHTS];     // rgb x intensity
float4 _WisLightMin[WIS_LIGHTS];     // the room a lamp belongs to (w = 1 when it has one)
float4 _WisLightMax[WIS_LIGHTS];
float4 _WisSpotPos[WIS_SPOTS];       // xyz, range
float4 _WisSpotDir[WIS_SPOTS];       // xyz, cos of the outer angle
float4 _WisSpotCol[WIS_SPOTS];       // rgb, cos of the inner angle
float4 _WisAmb;                      // light that is everywhere, indoors too
float4 _WisSkyAmb;                   // light from the sky, scaled by how much sky a corner sees
float4 _WisSunDir;
float4 _WisSunCol;
float4 _WisFogCol;
float4 _WisFog;                      // near, far, strength
float4 _WisGrid;                     // half the picture size in pixels, snap strength, texture swim
float _WisNight;                     // 0 day, 1 night: lit windows and lamps
float4 _WisTunnel;                   // the road tunnels: middle, half width, where they begin (north and south), how far until black

struct WisIn
{
    float4 pos : POSITION;
    float3 nrm : NORMAL;
    float4 col : COLOR;
    float2 uv : TEXCOORD0;
    UNITY_VERTEX_INPUT_INSTANCE_ID
};

struct WisOut
{
    float4 pos : SV_POSITION;
    noperspective float2 uvA : TEXCOORD0;
    float2 uvP : TEXCOORD1;
    float4 col : COLOR0;
    float fog : TEXCOORD2;
    float dark : TEXCOORD3;
    UNITY_VERTEX_OUTPUT_STEREO
};

float4 WisSnap(float4 c)
{
    if (_WisGrid.z <= 0 || c.w <= 0.02) return c;
    float2 p = c.xy / c.w;
    float2 s = floor(p * _WisGrid.xy + 0.5) / _WisGrid.xy;
    c.xy = lerp(p, s, _WisGrid.z) * c.w;
    return c;
}

float3 WisLight(float3 wp, float3 n, float sky, float wrap)
{
    float3 L = _WisAmb.rgb;
    L += sky * (_WisSkyAmb.rgb * (0.8 + 0.2 * n.y) + _WisSunCol.rgb * saturate(dot(n, _WisSunDir.xyz) * (1 - wrap) + wrap));
    int count = min(_WisLightCount, WIS_LIGHTS);
    for (int i = 0; i < count; i++)
    {
        if (_WisLightMin[i].w > 0.5 && (any(wp < _WisLightMin[i].xyz) || any(wp > _WisLightMax[i].xyz))) continue;
        float3 d = _WisLightPos[i].xyz - wp;
        float dist = length(d);
        float a = saturate(1 - dist / _WisLightPos[i].w);
        a *= a * (3 - 2 * a);
        float nl = saturate(dot(n, d / max(dist, 1e-3)) * 0.65 + 0.35 + wrap * 0.3);
        L += _WisLightCol[i].rgb * a * nl;
    }
    for (int s = 0; s < WIS_SPOTS; s++)
    {
        float range = _WisSpotPos[s].w;
        if (range <= 0) continue;
        float3 d = _WisSpotPos[s].xyz - wp;
        float dist = length(d);
        float3 u = d / max(dist, 1e-3);
        float cone = smoothstep(_WisSpotDir[s].w, _WisSpotCol[s].w, dot(-u, _WisSpotDir[s].xyz));
        float a = saturate(1 - dist / range);
        L += _WisSpotCol[s].rgb * cone * a * saturate(dot(n, u) * 0.6 + 0.4);
    }
    return L;
}

float WisFogAmount(float3 wp)
{
    float d = distance(wp, _WorldSpaceCameraPos);
    return saturate((d - _WisFog.x) / max(0.01, _WisFog.y - _WisFog.x)) * _WisFog.z;
}

// daylight stops a few steps into a road tunnel, for the walls and for whatever drives in
float WisTunnelDark(float3 wp)
{
    float d = abs(wp.z) - _WisTunnel.z;
    if (_WisTunnel.w <= 0 || d <= 0 || wp.y > 7.2 || abs(wp.x - _WisTunnel.x) > _WisTunnel.y) return 1;
    float k = saturate(1 - d / _WisTunnel.w);
    return k * k * .9;
}

// textures swim like on the old machine, but never so far that big walls fold into zigzags
float2 WisUv(WisOut i)
{
    float2 d = (i.uvA - i.uvP) * _WisGrid.w;
    return i.uvP + d / (1 + length(d) * 22);
}
#endif

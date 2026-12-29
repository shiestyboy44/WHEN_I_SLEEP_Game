Shader "WIS/World"
{
    Properties
    {
        _MainTex ("Texture", 2D) = "white" {}
        _Color ("Tint", Color) = (1,1,1,1)
        _Cut ("Cut-out below", Range(0,1)) = 0
        _Glow ("Own light", Range(0,2)) = 0
        _NightGlow ("Own light at night", Range(0,2)) = 0
        _Alpha ("Opacity", Range(0,1)) = 1
        _Sky ("Sky exposure (-1 = from the model)", Range(-1,1)) = -1
        _Wrap ("Soft light", Range(0,1)) = 0
        [Enum(UnityEngine.Rendering.CullMode)] _Cull ("Cull", Float) = 2
        [Enum(UnityEngine.Rendering.BlendMode)] _Src ("Source blend", Float) = 1
        [Enum(UnityEngine.Rendering.BlendMode)] _Dst ("Target blend", Float) = 0
        [Toggle] _ZW ("Write depth", Float) = 1
        _Off ("Depth offset", Float) = 0
        _FogK ("Fog", Range(0,1)) = 1
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            Cull [_Cull] Blend [_Src] [_Dst] ZWrite [_ZW] Offset [_Off], [_Off]
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include "Wis.hlsl"
            TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
            CBUFFER_START(UnityPerMaterial)
                float4 _MainTex_ST, _Color;
                float _Cut, _Glow, _NightGlow, _Alpha, _Sky, _Wrap, _Cull, _Src, _Dst, _ZW, _Off, _FogK;
            CBUFFER_END
            WisOut vert(WisIn v)
            {
                WisOut o; UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                float3 wp = TransformObjectToWorld(v.pos.xyz);
                float3 n = normalize(TransformObjectToWorldNormal(v.nrm));
                if (_Cull < 1.5 && dot(n, _WorldSpaceCameraPos - wp) < 0) n = -n;
                o.pos = WisSnap(TransformWorldToHClip(wp));
                o.uvA = o.uvP = TRANSFORM_TEX(v.uv, _MainTex);
                float sky = _Sky < 0 ? v.col.a : _Sky;
                float glow = saturate(_Glow + _NightGlow * _WisNight);
                float3 L = WisLight(wp, n, sky, _Wrap); L *= min(1, 1.5 / max(0.01, max(L.r, max(L.g, L.b))));     // bright, but it keeps its colour
                L = lerp(L, max(1, _Glow), glow);
                o.col = float4(v.col.rgb * _Color.rgb * L, _Alpha * _Color.a);
                o.fog = WisFogAmount(wp) * _FogK; o.dark = WisTunnelDark(wp);
                return o;
            }
            float4 frag(WisOut i) : SV_Target
            {
                float4 t = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, WisUv(i));
                if (_Cut > 0) clip(t.a - _Cut);
                float3 c = t.rgb * i.col.rgb;
                float a = (_Cut > 0 ? 1 : t.a) * i.col.a;
                if (_Dst == 1) return float4(c * a * (1 - i.fog) * i.dark, a);     // additive light fades out in fog
                return float4(lerp(c, _WisFogCol.rgb, i.fog) * i.dark, a);
            }
            ENDHLSL
        }
    }
}

Shader "WIS/Held"
{
    // Hands and tools. They have their own fixed lens and sit in front of everything, so they never change size or poke through walls.
    Properties
    {
        _MainTex ("Texture", 2D) = "white" {}
        _Color ("Tint", Color) = (1,1,1,1)
        _Cut ("Cut-out below", Range(0,1)) = 0
        _Glow ("Own light", Range(0,2)) = 0
        _Alpha ("Opacity", Range(0,1)) = 1
        [Enum(UnityEngine.Rendering.CullMode)] _Cull ("Cull", Float) = 2
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry-10" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            Cull [_Cull]
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex vert
            #pragma fragment frag
            #include "Wis.hlsl"
            TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
            float4x4 _WisHeldProj; float4 _WisHeldLight; float4 _WisHeldSky;
            CBUFFER_START(UnityPerMaterial)
                float4 _MainTex_ST, _Color; float _Cut, _Glow, _Alpha, _Cull;
            CBUFFER_END
            WisOut vert(WisIn v)
            {
                WisOut o; UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                float3 wp = TransformObjectToWorld(v.pos.xyz);
                float3 n = normalize(TransformObjectToWorldNormal(v.nrm));
                float4 c = mul(_WisHeldProj, float4(TransformWorldToView(wp), 1));
                #if UNITY_REVERSED_Z
                c.z = c.z * 0.08 + 0.92 * c.w;
                #else
                c.z = c.z * 0.08 - 0.92 * c.w;
                #endif
                o.pos = WisSnap(c);
                o.uvA = o.uvP = TRANSFORM_TEX(v.uv, _MainTex);
                // lit from where the player stands, with a little light of its own so the hands always read
                float3 L = WisLight(_WorldSpaceCameraPos, n, _WisHeldSky.x, 0.45) * 0.92 + _WisHeldLight.rgb;
                o.col = float4(v.col.rgb * _Color.rgb * lerp(min(L, 1.4), 1, saturate(_Glow)), _Alpha);
                o.fog = 0; o.dark = 1;
                return o;
            }
            float4 frag(WisOut i) : SV_Target
            {
                float4 t = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, WisUv(i));
                if (_Cut > 0) clip(t.a - _Cut);
                return float4(t.rgb * i.col.rgb, 1);
            }
            ENDHLSL
        }
    }
}

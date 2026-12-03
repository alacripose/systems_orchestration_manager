# The family stack

Recorded after two corrections: Shokado was linked and ignored, then nvbridge was left out of the
stack list. Both were the same fault — a stack built from what I had read recently instead of from the
family's own records.

## The six components

| component | what it is, measured | evidence |
|---|---|---|
| **nvbridge** | the Vulkan renderer path: Mesa Dzn (Vulkan-on-D3D12) in WSL2 onto the physical NVIDIA GPU. gates_held=3; gates_total=4; artifact=libvulkan_dzn.so, 9.7 MB; adapter=RTX 2070 SUPER, DRIVER_ID_MESA_DOZEN; presentation=4 images, 17 frames, all VK_SUCCESS; blocked=gate 4: Dzn is Vulkan 1.2; the target renderer references 1.3 + ray tracing | projects/nvbridge/README.md, projects/nvbridge/reports/closeout.json |
| **Shokado** | the GPU compiler: IR, verifier, linker, optimizer, codegen (SPIR-V, DXIL, AIR, GLSL), VM. language=C; dependencies=none; build=make; make install; make unified; verified_here=built on Debian 13.5 / gcc 14.2; Bento fragment shader -> 2,637-byte SPIR-V; skd-val exit 0 | github.com/shokado/shokado |
| **Bento** | the GPU language on Shokado. relationship=a client of the infrastructure, like clang for LLVM | shokado.org/language.html |
| **dl-openshell** | panorama UI shell and window manager. lineage=the family's existing shell the register names instead of raw html | family repo dl-openshell |
| **gpui** | the window and input surface. version=0.2.2; verified_here=builds and produces an 11.4 MB binary | F:/gpui-probe/build.log |
| **popit-shell** | the contour: roles, materials, frame identities, motion, nine-slice. roles=10; materials=7; frames=4; motions=5; nine_slice=8 cubic segments, measured from the page 9 PDF content stream | F:/Documents/popit-shell/ui/{package.js,contour-theme.css,contour.json} |

## The shader path, because the components are a path and not a list

```
    Bento source
    bto-c --gen=<target>
    Shokado IR -> verifier -> optimizer
    SPIR-V -> nvbridge (Vulkan on D3D12, WSL2, physical GPU)
    DXIL -> D3D12 directly
    AIR -> Metal
    GLSL -> OpenGL / GLES
    gpui window, painted from the popit-shell contour
    dl-openshell panorama shell
```

Read the other way, which is how the *failure* reads: nothing in that chain works if any one link is
absent. A gpui window with no shader path cannot draw the contour's material layer. A Shokado SPIR-V
module with no nvbridge has no Vulkan renderer to reach the physical GPU from WSL2. And a contour with
no nvbridge or gpui to paint it is a CSS file.

## Which joins are real

| join | state | evidence |
|---|---|---|
| Shokado -> SPIR-V | verified | 2,637-byte module on Debian, skd-val exit 0 |
| nvbridge -> presentation | verified | 17 frames VK_SUCCESS, RTX 2070 SUPER |
| Shokado SPIR-V -> nvbridge renderer | verified | bto-c -> skd-llc --target=spirv -> 552-byte module -> vkCreateShaderModule VK_SUCCESS and vkCreatePipelineLayout VK_SUCCESS on Microsoft Direct3D12 (NVIDIA GeForce RTX 2070 SUPER), api 1.2.305, dzn=1 |
| Shokado SPIR-V 1.3 features -> Dzn | NOT JOINED | Dzn is Vulkan 1.2 and the target renderer wants 1.3 plus ray tracing. A module accepted at 1.2 says nothing about 1.3 features, so nvbridge's gate 4 stays blocked. |
| gpui surface -> popit-shell contour | verified | 28/28 selftest held, contour prints its ten roles and its derived ground |

## The measured limit

nvbridge's gate 4 is **blocked, not held**: Dzn implements Vulkan 1.2 and the target renderer
references 1.3 plus ray tracing. So a public example that claimed "Shokado SPIR-V runs on the family
GPU path" would be claiming a gate that did not pass. What is true is narrower: both halves are
verified separately, and **they have not been joined**. That is the next real join rather than a claim.

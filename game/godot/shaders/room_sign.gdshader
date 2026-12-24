// Signs and stains lying on a surface: the same with holes.
shader_type spatial;
render_mode cull_disabled, blend_mix, depth_draw_never;
#define SIGN
#include "room.gdshaderinc"

// A hull without a scratch: looks the same as ship_hurt, drawn faster.
shader_type spatial;
render_mode cull_disabled;
#define DAMAGE
#define WHOLE
#include "ship.gdshaderinc"

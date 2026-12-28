// The world of the game "Grandma's Aaruul": every body is a distance function, lit by one warm lamp. tools/ger.py puts
// "#version", "#define SCENE" and the size in front. Scenes: 0 the ger, 1 the goat, 2 one aaruul, 3 a bowl of flavour.
precision highp float;
uniform vec2 size;
uniform int shape, flavour, pattern;    // of an aaruul; pattern 0 is plain; flavour also picks the bowl
uniform float walk;                     // how far the goat is in its step, 0 to 1
uniform int mood;                       // of the grandparents: 0 calm, 1 happy, 2 sad
out vec4 colour;

const float PI = 3.14159265;
float smin(float a, float b, float k) { float h = max(k - abs(a - b), 0.) / k; return min(a, b) - h * h * k * .25; }
float smax(float a, float b, float k) { return -smin(-a, -b, k); }
mat2 turn(float a) { float c = cos(a), s = sin(a); return mat2(c, -s, s, c); }
float hash(vec3 p) { p = fract(p * .3183 + .1); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float noise(vec3 x) {
  vec3 i = floor(x), f = fract(x); f = f * f * (3. - 2. * f);
  return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y),
             mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
float ball(vec3 p, float r) { return length(p) - r; }
float egg(vec3 p, vec3 r) { float k = length(p / r); return k * (k - 1.) / length(p / (r * r)); }
float box(vec3 p, vec3 b, float r) { vec3 q = abs(p) - b + r; return length(max(q, 0.)) + min(max(q.x, max(q.y, q.z)), 0.) - r; }
float tube(vec3 p, float h, float r, float e) { vec2 d = abs(vec2(length(p.xz), p.y)) - vec2(r, h) + e; return min(max(d.x, d.y), 0.) + length(max(d, 0.)) - e; }
float ring(vec3 p, float R, float r) { return length(vec2(length(p.xz) - R, p.y)) - r; }
float bone(vec3 p, vec3 a, vec3 b, float r, float s) {          // a limb that gets thinner
  vec3 ab = b - a, ap = p - a; float t = clamp(dot(ap, ab) / dot(ab, ab), 0., 1.);
  return length(ap - ab * t) - mix(r, s, t);
}
float line(vec2 p, vec2 a, vec2 b) { vec2 q = p - a, d = b - a; return length(q - d * clamp(dot(q, d) / dot(d, d), 0., 1.)); }

vec2 hit;                                                        // distance and material of the nearest body so far
void add(float d, float m) { if (d < hit.x) hit = vec2(d, m); }

// the hammer pattern in a cell of 16 by 12
float hammer(vec2 p) {
  p.x = mod(p.x, 16.);
  float d = min(line(p, vec2(-3, 10), vec2(19, 10)), line(p, vec2(13, 10), vec2(13, 2.5)));
  return min(min(d, line(p, vec2(13, 2.5), vec2(4, 2.5))), min(line(p, vec2(4, 2.5), vec2(4, 7)), line(p, vec2(4, 7), vec2(9, 7))));
}

#if SCENE == 2
// ---------- aaruul: a pressed relief with two paints ----------
vec2 relief;                                                     // height 0 to 1, paint 0 to 2
void ridge(float d, float w) { relief.x = max(relief.x, 1. - smoothstep(w * .45, w, abs(d))); }
void petal(vec2 p, float angle, float from, float to, float wide, float paint, int veins) {
  p = p * turn(angle); p.y -= from;
  float L = to - from, t = clamp(p.y / L, 0., 1.), w = wide * pow(sin(PI * pow(t, .8)), .75), d = abs(p.x) - w;
  if (p.y < -.03 || p.y > L + .03) return;
  float inside = step(d, -.03) * step(.02, p.y) * step(p.y, L - .02);
  ridge(d, .045);
  if (inside > .5) {
    relief.y = paint; relief.x = 0.;
    if (veins > 0) ridge(p.x, .03);
    if (veins > 1) relief.x = max(relief.x, .55 * (1. - smoothstep(.0, .016, abs(fract((p.y - abs(p.x) * .9) * 9.) - .5) / 9.)));
    if (veins < 0) relief.x = max(relief.x, 1. - smoothstep(.02, .035, length((p - vec2(0, L * .56)) * vec2(1.6, .55))));
  }
}
void motif(vec2 p) {
  float r = length(p), a = atan(p.x, p.y);
  if (pattern == 1) {                                            // hammers around a knot
    if (r > .47 && r < .9) relief = vec2(1. - smoothstep(1., 1.7, hammer(vec2(a / (2. * PI) * 16. * 10. + 80., (r - .47) / .43 * 12.))), 1.);
    ridge(r - .47, .05); ridge(r - .91, .045);
    if (r < .36) {
      vec2 q = abs(p); relief = vec2(0., 2.);
      ridge(min(q.x, q.y), .05); ridge(min(min(line(q, vec2(.1), vec2(.1, .25)), line(q, vec2(.1), vec2(.25, .1))), line(q, vec2(.1, .25), vec2(.25, .1))), .04);
    }
    ridge(r - .37, .055);
  } else if (pattern == 2) {                                     // a sprig in a wreath
    float k = floor(a / (2. * PI) * 10. + .5) / 10. * 2. * PI;
    petal(p, k, .68, .99, .17, 1., 1);
    ridge(r - .64, .055);
    if (r < .6) {
      vec2 f = p - vec2(.2, -.2);
      petal(p - vec2(-.42, -.3), .12, 0., .78, .2, 1., 2);
      petal(p - vec2(-.2, .1), 1.2, 0., .72, .19, 1., 2);
      float b = atan(f.x, f.y), t = floor(b / (2. * PI) * 6. + .5) / 6. * 2. * PI;
      if (length(f) < .34) { relief = vec2(0.); petal(f, t, .07, .33, .13, 2., 1); ridge(length(f) - .05, .05); }
    }
  } else if (pattern == 3) {                                     // a blossom with leaves between
    for (int i = 0; i < 4; i++) petal(p, float(i) * PI / 2., .3, .95, .2, 1., 2);
    for (int i = 0; i < 4; i++) { vec2 q = p * turn(float(i) * PI / 2. + PI / 4.); if (length((q - vec2(0, .42)) / vec2(.31, .44)) < 1.) relief = vec2(0.); petal(p, float(i) * PI / 2. + PI / 4., .05, .8, .29, 2., -1); }
    ridge(r - .03, .08);
  } else {                                                       // a turning rosette
    float k = floor(a / (2. * PI) * 9. + .5) / 9. * 2. * PI;
    petal(p, k, .6, .99, .2, 1., 1);
    if (r < .62) relief = vec2(smoothstep(.2, .8, cos(10. * (a + 1.9 * r))), 2.);
    ridge(r - .62, .06);
    if (r < .19) relief = vec2(.35 * noise(vec3(p * 40., 0.)), 1.);
    ridge(r - .19, .055);
  }
}
float outline(vec2 p) {
  if (shape == 0) return length(p) - 1.;
  if (shape == 1) return length(vec2(max(abs(p.x) - .5, 0.), p.y)) - .8;
  vec2 q = abs(p) - vec2(1.22, .74) + .16; return length(max(q, 0.)) + min(max(q.x, q.y), 0.) - .16;
}
void press(vec2 p) {
  relief = vec2(0.);
  float d = outline(p);
  if (d > -.02) return;
  if (pattern > 0) {
    float s = shape == 0 ? 1.1 : 1.42;
    if (shape > 0 && abs(p.x) > .62) { vec2 q = vec2(p.y, abs(p.x) - .68); for (int i = -1; i < 2; i++) petal(q, float(i) * .95, .03, .46, .12, i == 0 ? 2. : 1., 1); }
    if (length(p) * s < .95) { relief = vec2(0.); motif(p * s); }
  }
  ridge(d + .06, .035);
}
vec2 map(vec3 p) {
  hit = vec2(1e3, 0.);
  float d = outline(p.xz), a = shape == 0 ? atan(p.z, p.x) * 24. : abs(d + .0) < .3 && abs(p.x) < (shape == 1 ? .5 : 1.1) && abs(p.z) > .55 ? p.x * 24. : shape == 1 ? atan(p.z, abs(p.x) - .5) * 19. + 1.4 : p.z * 24.;
  d += .028 * cos(a) * smoothstep(.12, -.05, p.y - .2);
  vec2 w = vec2(d, abs(p.y) - .27) + .07;
  press(p.xz);
  float body = length(max(w, 0.)) + min(max(w.x, w.y), 0.) - .07;
  if (p.y > .1) body -= .05 * relief.x;
  add(body - .004 * noise(p * 26.), 1.);
  hit.x *= .7;
  return hit;
}
#endif

#if SCENE == 3
// ---------- a silver-footed bowl with what gives the flavour ----------
vec2 map(vec3 p) {
  hit = vec2(1e3, 0.);
  float r = length(p.xz);
  float shell = max(abs(length(p - vec3(0, 1., 0)) - 1.) - .05, p.y - .86);
  add(smin(shell, tube(p - vec3(0, -.02, 0), .1, .42, .04), .1), 2.);
  add(ring(p - vec3(0, .87, 0), 1., .06), 3.);
  add(max(length(p - vec3(0, 1., 0)) - .96, p.y - .74), 4.);
  if (flavour == 0) {
    vec3 q = p - vec3(0, .74, 0); float m = egg(q, vec3(.86, .42, .86));
    for (int i = 0; i < 9; i++) { float a = float(i) * 2.4, s = .16 + .07 * float(i); m = smin(m, ball(q - vec3(cos(a) * s, .36 - .3 * s * s, sin(a) * s), .15 + .05 * sin(float(i) * 7.)), .12); }
    add(m - .02 * noise(p * 11.), 5.);
  } else for (int i = 0; i < 34; i++) {
    float n = float(i), a = n * 2.39996, s = .152 * sqrt(n), z = flavour == 1 ? .19 : .15;
    if (flavour == 2) s *= 1.02;
    vec3 c = vec3(cos(a) * s, .82 + .3 * (1. - s * s) + .04 * sin(n * 3.1), sin(a) * s), q = p - c;
    if (flavour == 1) add(max(ball(q, z), -ball(q - normalize(vec3(c.x * .6, .8, c.z * .6 + .5)) * z * 1.16, z * .42)), 6.);
    else { q.xy *= turn(n * 1.7); add(egg(q, vec3(z * 1.15, z * .92, z * .92)), 7.); }
  }
  if (flavour > 0) for (int i = 0; i < 2; i++) {
    vec3 q = p - vec3(.34 - .5 * float(i), 1.26, .26 + .12 * float(i)); q.xz *= turn(.7 + 2.1 * float(i)); q.xy *= turn(-.35);
    q.y += q.z * q.z * 1.4; float w = flavour == 1 ? .17 : .085;
    add(max(egg(q, vec3(.36, .3, w)), abs(q.y) - .018) * .7, 8.);
  }
  hit.x *= .8;
  return hit;
}
#endif

#if SCENE == 1
// ---------- the goat, walking to the right with a rack on its back ----------
vec3 step_(float at) { float a = 2. * PI * at; return vec3(.36 * cos(a), .2 * max(0., sin(a)), 0.); }
vec2 map(vec3 p) {
  hit = vec2(1e3, 0.);
  add(p.y, 9.);                                                  // the ground only takes the shadow
  float bob = .03 * cos(4. * PI * walk);
  vec3 q = p - vec3(0, bob, 0);
  float curl = .03 * noise(q * 9.) + .018 * noise(q * 19.);
  float body = smin(egg(q - vec3(-.1, 1.2, 0), vec3(.92, .5, .44)), egg(q - vec3(.56, 1.28, 0), vec3(.44, .47, .4)), .3);
  body = smin(body, egg(q - vec3(-.68, 1.22, 0), vec3(.42, .45, .4)), .2);
  float nod = .05 * sin(4. * PI * walk + .6);
  vec3 h = q - vec3(1.22, 2.06, 0); h.xy *= turn(-nod);
  body = smin(body, bone(q, vec3(.74, 1.42, 0), vec3(1.12, 1.98, 0), .33, .23), .2);
  body = smin(body, bone(q, vec3(.98, 1.42, 0), vec3(.92, 1.0, 0), .2, .07), .16);
  body = smin(body, bone(q, vec3(-1.02, 1.42, 0), vec3(-1.26, 1.7 + .04 * sin(4. * PI * walk), 0), .12, .06), .12);
  add(body - curl, 1.);
  float head = smin(egg(h, vec3(.31, .27, .24)), bone(h, vec3(.12, -.04, 0), vec3(.42, -.2, 0), .2, .135), .1);
  add(head - .008 * noise(h * 20.), 2.);
  add(bone(h, vec3(.34, -.32, 0), vec3(.26, -.64, 0), .085, .02) - .012 * noise(h * vec3(30, 8, 30)), 1.);
  vec3 s = vec3(h.xy, abs(h.z));
  add(egg(s - vec3(.53, -.17, .06), vec3(.045, .035, .045)), 3.);
  add(ball(s - vec3(.15, .08, .185), .095), 4.);
  add(ball(s - vec3(.185, .085, .235), .062), 5.);
  add(ball(s - vec3(.215, .12, .278), .02), 4.);
  vec3 e = s - vec3(-.1, .06, .36); e.xy *= turn(.5); add(max(egg(e, vec3(.12, .075, .22)), -egg(e - vec3(.05, .02, .03), vec3(.09, .06, .16))), 2.);
  float horn = min(bone(s, vec3(-.03, .2, .1), vec3(-.14, .48, .15), .088, .076), min(bone(s, vec3(-.14, .48, .15), vec3(-.38, .62, .21), .076, .054), bone(s, vec3(-.38, .62, .21), vec3(-.62, .52, .27), .054, .024)));
  add(horn + .008 * sin(length(s.xy - vec2(-.35, .2)) * 6. + atan(s.y - .2, s.x + .35) * 26.), 6.);
  for (int i = 0; i < 4; i++) {
    float front = float(i / 2), near = float(i % 2) * 2. - 1.;
    vec3 hip = vec3(mix(-.68, .56, front), 1.02, near * .21), foot = vec3(hip.x + .02, .1, hip.z) + step_(walk + (front > .5 ? 0. : .25) + (near > 0. ? .5 : 0.));
    vec3 knee = mix(hip, foot, .5) + vec3((front > .5 ? .09 : -.1) * (1. + 2. * foot.y), 0, 0);
    float leg = smin(bone(q, hip, knee, .2, .105), bone(p, knee, foot, .1, .082), .07);
    add(leg - .008 * noise(p * 20.), 2.);
    add(box(p - foot - vec3(.02, -.025, 0), vec3(.115, .075, .1), .04), 7.);
  }
  // blanket, strap and rack
  float cloth = max(abs(body - .06) - .02, max(abs(q.x + .06) - .52, .86 - q.y)); add(cloth, 8.);
  add(max(abs(body - .03) - .025, abs(q.x - .62 + (q.y - 1.2) * .25) - .05), 10.);
  vec3 k = q - vec3(-.06, 1.9, 0);
  float rack = box(k, vec3(1.04, .055, .3), .03);
  rack = min(rack, box(k - vec3(0, .1, .27), vec3(1.04, .13, .035), .03));
  vec3 b = k - vec3(0, .32, -.2); b.yz *= turn(-.22); rack = min(rack, box(b, vec3(1.04, .34 + .05 * cos(b.x * 6.04), .035), .03));
  vec3 u = vec3(abs(k.x) - 1.04, k.yz); rack = min(rack, min(box(u - vec3(0, .12, 0), vec3(.045, .2, .3), .03), ball(u - vec3(0, .36, .26), .075)));
  rack = min(rack, box(vec3(abs(k.x) - .4, k.y + .12, k.z), vec3(.06, .13, .24), .03));
  add(rack, 11.);
  hit.x *= .72;
  return hit;
}
#endif

#if SCENE == 0
// ---------- the ger, cut open towards us: door at the left, hoimor at the right, the hearth and two golden pillars between ----------
const float R = 5.3, WALL = 1.85, TOP = 4.05, CROWN = 1.05;
vec3 stand(vec3 p, float angle, float far) {                     // local space of something on the wall: z towards the middle
  float c = cos(angle), s = sin(angle); p -= vec3(c * far, 0, -s * far);
  return vec3(p.x * s + p.z * c, p.y, -p.x * c + p.z * s);
}
const float DOOR = 2.52, HOIMOR = .62;
vec3 sit(vec3 p, int who) { p -= who == 0 ? vec3(2.95, .16, -.55) : vec3(4.22, .16, -.95); p.xz *= turn(who == 0 ? -.38 : -.46); return p; }

void person(vec3 w, int who) {
  vec3 p = sit(w, who), s = vec3(abs(p.x), p.yz); float m = who == 0 ? 20. : 30.;
  if (length(p - vec3(0, 1., 0)) > 2.1) { add(length(p - vec3(0, 1., 0)) - 1.7, m); return; }
  float lift = mood == 1 ? 1. : 0., drop = mood == 2 ? 1. : 0.;
  p.y -= .03 * lift; s.y = p.y;
  float robe = bone(p, vec3(0, .42, 0), vec3(0, 1.06, 0), .56, .33);
  robe = smin(robe, egg(s - vec3(.48, .24, .34), vec3(.42, .23, .34)), .2);
  { float sash = max(abs(robe - .012) - .03, abs(p.y - .76 - .04 * p.z) - .075); add(sash - .008, m + 1.); }
  vec3 elbow = mix(vec3(.62, .78, .12), vec3(.68, 1.02, .2), lift), hand = mix(vec3(.24, .62, .54), vec3(.62, 1.5, .34), lift);
  float sleeve = min(bone(s, vec3(.33, 1.06, .02), elbow, .17, .16), bone(s, elbow, mix(elbow, hand, .82), .16, .15));
  robe = smin(robe, sleeve, .08);
  add(robe, m);
  
  add(min(ball(s - hand, .115), bone(s, hand, hand + vec3(-.05, .06 + .08 * lift, .04), .09, .06)), m + 2.);
  vec3 h = p - vec3(0, 1.5 - .05 * drop, .06); h.yz *= turn(.22 * drop - .12 * lift); vec3 g = vec3(abs(h.x), h.yz);
  float head = egg(h, vec3(.375, .36, .35)); head = smin(head, ball(g - vec3(.19, -.1, .2), .16), .12);
  add(head, m + 2.);
  add(egg(h - vec3(0, -.03, .385), vec3(.075, .062, .07)), m + 2.);
  if (mood != 1) { add(egg(g - vec3(.135, .055, .335), vec3(.042, .056, .03)), 60.); add(ball(g - vec3(.122, .078, .366), .012), 61.); }
  if (who == 0) {                                                // grandma: silver hair, a flowered scarf tied under the chin
    add(max(egg(h - vec3(0, .06, -.03), vec3(.4, .39, .38)), -(h.y - .14 + g.x * .1)), 40.);
    float scarf = max(egg(h - vec3(0, .06, -.05), vec3(.45, .44, .43)), -max(egg(h - vec3(0, -.06, .4), vec3(.36, .4, .4)), -1.));
    add(scarf, 41.);
    add(smin(ball(h - vec3(0, -.4, .27), .08), min(bone(h, vec3(0, -.4, .28), vec3(.16, -.58, .3), .05, .075), bone(h, vec3(0, -.4, .28), vec3(-.14, -.6, .3), .05, .075)), .04), 41.);
    add(ring((g - vec3(.14, .05, .36)).xzy, .095, .012), 62.); add(bone(h, vec3(-.05, .06, .4), vec3(.05, .06, .4), .011, .011), 62.);
  } else {                                                       // grandpa: a fur-brimmed hat with a knob, a white moustache and beard
    { vec3 b = h - vec3(0, .27, -.04); b.yz *= turn(.16); add(ring(b, .32, .1) - .025 * noise(h * 22.), 42.); }
    float crown = bone(h, vec3(0, .3, -.06), vec3(0, .68, -.1), .3, .05); add(crown, 43.); add(ball(h - vec3(0, .77, -.11), .065), 44.);
    float beard = min(bone(g, vec3(.02, -.12, .37), vec3(.2, -.2, .3), .05, .02), bone(h, vec3(0, -.27, .3), vec3(0, -.56, .34), .1, .02));
    add(beard - .008 * noise(h * vec3(40, 12, 40)), 45.);
  }
}
void hearth(vec3 p) {
  add(box(p - vec3(0, .58, 0), vec3(.44, .36, .4), .07), 3.);
  add(box(vec3(abs(p.x) - .32, p.y - .12, abs(p.z) - .28), vec3(.05, .13, .05), .02), 3.);
  add(box(p - vec3(0, .56, .4), vec3(.22, .17, .03), .03), 4.);
  add(tube(p - vec3(0, 2.8, -.22), 1.9, .085, .02), 3.);
  add(tube(p - vec3(0, .97, .02), .04, .34, .02), 3.);
  float pot = max(egg(p - vec3(0, 1.16, .02), vec3(.36, .24, .36)), p.y - 1.24); add(pot, 5.); add(ring(p - vec3(0, 1.24, .02), .33, .03), 5.);
  add(egg(p - vec3(0, 1.25, .02), vec3(.32, .09, .32)), 6.); add(ball(p - vec3(0, 1.37, .02), .045), 5.);
}
void sack(vec3 p) {
  p -= vec3(-4.02, 0, .55);
  if (length(p - vec3(0, .8, 0)) > 1.7) { add(length(p - vec3(0, .8, 0)) - 1.45, 7.); return; }
  float a = atan(p.z, p.x), fold = .018 * sin(a * 11. + p.y * 3.) + .03 * noise(p * 5.);
  float body = smin(egg(p - vec3(0, .5, 0), vec3(.74, .56, .66)), tube(p - vec3(0, .82, 0), .3, .52, .1), .2) + fold;
  body = max(body, -(egg(p - vec3(0, 1.2, 0), vec3(.47, .5, .45)))); add(body, 7.);
  add(ring(p - vec3(0, 1.13, 0), .53 + .02 * sin(a * 7.), .085) + fold, 8.);
  for (int i = 0; i < 8; i++) {
    float n = float(i), b = n * 2.4; vec3 q = p - vec3(cos(b) * .28, 1.1 + .055 * n * .6, sin(b) * .24 + .05);
    q.xz *= turn(n * 1.3); q.yz *= turn(.5 + .5 * sin(n * 4.)); add(tube(q, .06, .21, .035) - .006 * cos(atan(q.z, q.x) * 14.), 9. + mod(n, 3.) * .1);
  }
}
void furniture(vec3 p) {
  // two chests at the hoimor, with a mirror and pictures on them
  vec3 c = stand(p, HOIMOR, 4.55); vec3 q = vec3(abs(c.x) - .92, c.y - .58, c.z);
  add(box(q, vec3(.86, .48, .32), .04), 10.); add(box(q - vec3(0, .5, 0), vec3(.9, .04, .36), .02), 11.);
  add(box(c - vec3(0, 1.62, -.1), vec3(.42, .5, .04), .03), 12.); add(box(c - vec3(0, 1.62, -.075), vec3(.35, .43, .04), .02), 13.);
  add(box(vec3(abs(c.x) - .98, c.y - 1.42, c.z), vec3(.3, .32, .03), .02), 12.); add(box(vec3(abs(c.x) - .98, c.y - 1.42, c.z - .02), vec3(.24, .26, .03), .01), 14.);
  // a bed along the wall at the back
  vec3 b = stand(p, 1.85, 4.35); add(box(b - vec3(0, .32, 0), vec3(1.15, .3, .5), .05), 15.); add(box(b - vec3(0, .68, 0), vec3(1.1, .1, .47), .08), 16.);
  add(box(vec3(b.x + .75, b.y - .93, b.z + .1), vec3(.28, .2, .16), .13), 17.); add(box(vec3(abs(b.x) - 1.15, b.y - .55, b.z), vec3(.05, .52, .5), .04), 11.);
  // the horse-head fiddle beside it
  vec3 f = stand(p, 1.17, 4.75) - vec3(0, .25, .1); f.xy *= turn(.1); float w = .3 - .1 * clamp((f.y - .35) / .7, -.5, .5);
  add(box(f - vec3(0, .45, 0), vec3(w, .36, .09), .04) * .9, 18.); add(box(f - vec3(0, 1.15, .03), vec3(.035, .5, .035), .015), 19.);
  add(min(bone(f, vec3(0, 1.62, .03), vec3(0, 1.86, .06), .06, .055), bone(f, vec3(0, 1.86, .06), vec3(.0, 1.8, .24), .055, .035)), 19.);
  add(box(vec3(abs(f.x) - .1, f.y - 1.58, f.z), vec3(.07, .014, .014), .01), 19.);
  // the low table with a plate
  vec3 t = p - vec3(3.35, 0, 1.0); add(box(t - vec3(0, .5, 0), vec3(.85, .05, .42), .03), 11.); add(box(t - vec3(0, .4, 0), vec3(.76, .08, .35), .02), 10.);
  add(box(vec3(abs(t.x) - .7, t.y - .2, abs(t.z) - .3), vec3(.05, .22, .05), .02), 11.);
  vec3 d = t - vec3(-.18, .575, .02); add(smax(egg(d, vec3(.5, .08, .33)), -egg(d - vec3(0, .07, 0), vec3(.44, .07, .28)), .02), 50.);
  vec3 e = t - vec3(.55, .56, .08); add(max(max(ball(e - vec3(0, .15, 0), .16), -ball(e - vec3(0, .17, 0), .135)), e.y - .16), 5.); add(tube(e - vec3(0, .1, 0), .012, .11, .005), 51.);
  // felt cushions under the two
  add(box(p - vec3(3.6, .08, -.65), vec3(1.65, .09, .85), .07), 52.);
}
vec2 map(vec3 p) {
  hit = vec2(1e3, 0.);
  float r = length(p.xz), a = atan(-p.z, p.x);
  add(p.y, r < R + .05 ? 1. : 2.);
  // wall: felt outside, cloth, and the red lattice in front of it, with a hole for the door
  vec3 d = stand(p, DOOR, R); float hole = box(d - vec3(0, .85, 0), vec3(.62, .85, .6), .02);
  if (abs(r - R) < .6 && p.y < WALL + .5) {
    float wall = max(max(abs(r - R) - .05, p.y - WALL), p.z - .9); wall = max(wall, -hole); add(wall, 70.);
    vec2 u = vec2(a * R, p.y); const float P = .46; float c1 = (abs(mod(u.x + u.y, P) - P / 2.)) * .707, c2 = (abs(mod(u.x - u.y, P) - P / 2.)) * .707;
    float slat = min(length(max(vec2(c1 - .02, abs(r - R + .1) - .012), 0.)), length(max(vec2(c2 - .02, abs(r - R + .135) - .012), 0.))) - .012;
    add(max(max(max(slat, p.y - WALL), p.z - .9), -hole), 71.);
    add(max(max(abs(r - R + .17) - .012, abs(p.y - WALL + .16) - .2), p.z - .9), 72.);
  } else add(max(abs(r - R) - .3, p.y - WALL), 70.);
  // the door: frame, and one leaf that stands open
  float frame = max(box(d - vec3(0, .9, .05), vec3(.78, .94, .12), .03), -box(d - vec3(0, .84, 0), vec3(.6, .84, 1.), .02)); add(frame, 11.);
  vec3 l = d - vec3(-.62, .84, .1); l.xz *= turn(-1.2); add(box(l - vec3(.3, 0, 0), vec3(.3, .82, .035), .02), 73.);
  // roof: poles from the wall to the crown, cotton above them
  vec2 k = normalize(vec2(CROWN - R, TOP - WALL)), o = vec2(r - R, p.y - WALL); float along = dot(o, k), up = dot(o, vec2(-k.y, k.x)) * -1.;
  float L = length(vec2(CROWN - R, TOP - WALL));
  add(max(max(abs(up - .1) - .04, -along - .1), max(along - L, p.z - .15)), 74.);
  const float N = 52.; float da = mod(a, 2. * PI / N) - PI / N; float pole = length(vec2(up + .03, r * sin(da))) - .05;
  add(max(max(pole, -along), max(along - L, p.z - .12)), 75.);
  vec3 c = p - vec3(0, TOP, 0); add(ring(c, CROWN, .11), 76.); add(ring(c - vec3(0, .12, 0), .5, .055), 76.);
  { float s = mod(a, PI / 4.) - PI / 8.; add(max(length(vec2(c.y - .12 * (1. - r / CROWN) - .02, r * sin(s))) - .045, r - CROWN), 76.); }
  // golden pillars
  vec3 b = vec3(abs(p.x) - .98, p.y, p.z); add(tube(b - vec3(0, TOP / 2., 0), TOP / 2., .085, .02), 77.);
  add(min(tube(b - vec3(0, .1, 0), .1, .17, .04), min(ring(b - vec3(0, 3.3, 0), .09, .05), ring(b - vec3(0, 1.1, 0), .09, .04))), 78.);
  add(box(b - vec3(0, TOP - .26, 0), vec3(.36 - .2 * clamp((TOP - .1 - p.y) * 2.5, 0., 1.), .16, .08), .04) * .8, 78.);
  hearth(p); sack(p); furniture(p); person(p, 0); person(p, 1);
  hit.x *= .78;
  return hit;
}
#endif

// ---------- what things look like ----------
struct Look { vec3 tint; float shine; float soft; };            // soft: how much light goes through, as in curd and wool
vec3 hex(int c) { vec3 v = vec3(c >> 16 & 255, c >> 8 & 255, c & 255) / 255.; return pow(v, vec3(2.2)); }
float mark(float d, float w) { return 1. - smoothstep(w - .012, w + .012, d); }

#if SCENE == 0
vec3 wood(vec3 p, vec3 base) { float g = noise(vec3(p.x * 2., p.y * 14., p.z * 2.)); return base * (.82 + .3 * g); }
vec3 painted(vec2 u, vec3 base) {                                // orange furniture with a frame and scrolls in gold and green
  vec3 c = base; float e = max(abs(u.x) - .78, abs(u.y) - .38);
  c = mix(c, hex(0x1f7a5c), mark(abs(e + .05), .03)); c = mix(c, hex(0xffc83a), mark(abs(e + .12), .016));
  vec2 q = vec2(abs(u.x) - .34, u.y); float s = abs(length(q) - .17 - .03 * atan(q.y, q.x)); c = mix(c, hex(0xffc83a), mark(s, .028));
  c = mix(c, hex(0x2a6fb0), mark(length(q) - .05, .02)); return mix(c, hex(0xf6efdc), mark(length(vec2(u.x, u.y)) - .05, .02));
}
vec3 face(vec3 p, vec3 c, int who) {
  vec3 h = p - vec3(0, 1.5 - (mood == 2 ? .05 : 0.) + (mood == 1 ? .03 : 0.), .06); h.yz *= turn(mood == 2 ? .22 : mood == 1 ? -.12 : 0.);
  if (h.z < .05) return c;
  vec2 g = vec2(abs(h.x), h.y); vec3 ink = hex(0x3a1c10);
  c = mix(c, hex(0xf07a5c), .55 * exp(-pow(length(g - vec2(.23, -.08)) / .09, 2.)));
  float brow = mood == 2 ? line(g, vec2(.07, .2), vec2(.21, .13)) : line(g, vec2(.08, .17), vec2(.2, .165)) - .004;
  c = mix(c, who == 0 ? hex(0x9a8f88) : hex(0xeeeae2), mark(brow, .018));
  if (mood == 1) { vec2 q = g - vec2(.135, .03); c = mix(c, ink, mark(max(abs(length(q) - .052), -q.y), .013)); }
  vec2 m = h.xy - vec2(0, who == 0 ? -.17 : -.185);
  if (mood == 1) { float o = max(length(m * vec2(1., 1.15) + vec2(0, -.01)) - .095, m.y); c = mix(c, hex(0x8c1f1a), mark(o, .005)); c = mix(c, hex(0xffffff), mark(max(o + .01, .0 - m.y - .028), .004)); }
  else if (mood == 0) c = mix(c, ink, mark(max(abs(length(m - vec2(0, .1)) - .115), m.y + .0), .011));
  else c = mix(c, ink, mark(max(abs(length(m + vec2(0, .1)) - .085), -m.y - .06), .011));
  return c;
}
vec3 silk(vec3 p, vec3 base, vec3 gold) {                        // round medallions woven into the robe
  vec2 u = vec2(atan(p.x, p.z) * .62, p.y) * 4.4; u.x += .5 * mod(floor(u.y), 2.); vec2 q = fract(u) - .5; float r = length(q);
  vec3 c = mix(base, gold, .5 * mark(abs(r - .3), .035)); return mix(c, gold, .5 * mark(min(abs(q.x), abs(q.y)) + step(.2, r), .03));
}
Look look(vec3 p, float m, vec3 n) {
  float r = length(p.xz), a = atan(-p.z, p.x);
  if (m < 1.5) {                                                 // boards, and on them the rug
    vec3 c = wood(vec3(p.z * .3, p.x * .5, floor(p.z / .42) * 7.), hex(0xb0703a)) * (1. - .45 * mark(abs(mod(p.z, .42) - .21) - .2, .0));
    vec2 u = vec2(p.x - .1, p.z - 1.55); float e = max(abs(u.x) - 3.15, abs(u.y) - 1.15);
    if (e < 0.) {
      c = hex(0xb22a22);
      if (e > -.4) { vec2 w = abs(u.x) - 3.15 > abs(u.y) - 1.15 ? vec2(u.y, -e) : vec2(u.x, -e); c = mix(hex(0x1c4f7c), hex(0xf2bd45), mark((hammer(vec2(w.x * 26. + 160., 14. - w.y * 34.)) - 1.) / 26., .012)); }
      c = mix(c, hex(0xf6e3b0), mark(min(abs(e + .02), abs(e + .42)), .018));
      if (e < -.44) { vec2 q = vec2(abs(u.x) < .55 ? u.x : abs(abs(u.x) - 1.55) , u.y * 1.0); float t = length(q); float pet = .33 + .06 * cos(8. * atan(q.y, q.x)); c = mix(c, hex(0xf2bd45), mark(abs(t - pet), .022)); c = mix(c, hex(0x2a7d8a), mark(t - .17, .0)); c = mix(c, hex(0xf6e3b0), mark(t - .07, .0)); }
      c *= .86 + .28 * noise(vec3(p.x * 60., p.z * 60., 1.));
      return Look(c, .02, .1);
    }
    return Look(c, .25, 0.);
  }
  if (m < 2.5) return Look(mix(hex(0x7fae3f), hex(0x5a8a30), noise(p * 3.)) * (.8 + .4 * noise(p * 20.)), .0, .2);
  if (m < 3.5) return Look(hex(0x3c4046), .7, 0.);
  if (m < 4.5) { vec2 u = p.xy - vec2(0, .5); float f = noise(vec3(u * 14., 3.)); return Look(mix(hex(0xff5a14), hex(0xffd24a), f) * 2.6, .0, 1.); }
  if (m < 5.5) return Look(hex(0xc9ced2), 1., 0.);
  if (m < 6.5) return Look(hex(0xd9dde0), .9, 0.);
  if (m < 8.5) { vec3 q = p * 46.; float weave = .5 + .5 * sin(q.x + q.z) * sin(q.y); vec3 c = mix(hex(0xb98d55), hex(0xe0bb80), weave); vec3 s = p - vec3(-4.02, .55, .55); float b = length(s.xy * vec2(1., 1.)); if (s.z > .2 && m < 7.5) { c = mix(c, hex(0x9c2d1c), mark(abs(b - .27), .022)); vec2 g = abs(s.xy); c = mix(c, hex(0x9c2d1c), mark(min(min(g.x, g.y), abs(g.x + g.y - .17)) + step(.25, b), .016)); } return Look(c, .03, .1); }
  if (m < 9.5) return Look(m < 9.05 ? hex(0xfaf1d9) : m < 9.15 ? hex(0x7f95dc) : hex(0xf59a30), .1, .5);
  if (m < 10.5) { vec3 c = stand(p, HOIMOR, 4.55); vec3 t = p - vec3(3.35, 0, 1.); return Look(length(t) < 1.3 ? painted(vec2(t.x, (t.y - .4) * 3.4), hex(0xe8651c)) : painted(vec2(abs(c.x) - .92, c.y - .58), hex(0xe8651c)), .55, 0.); }
  if (m < 11.5) return Look(wood(p, hex(0xc9431c)), .55, 0.);
  if (m < 12.5) return Look(hex(0xe5a92e), .8, 0.);
  if (m < 13.5) return Look(hex(0xbfe0ea), 1., 0.);
  if (m < 14.5) { vec3 c = stand(p, HOIMOR, 4.55); vec2 u = vec2(abs(c.x) - .98, c.y - 1.42); vec3 k = mix(hex(0x9fd0e0), hex(0x7fae3f), step(u.y, -.05 + .04 * sin(u.x * 12. + sign(c.x)))); k = mix(k, hex(0x8a4a22), mark(length((u - vec2(.02, -.06)) * vec2(.7, 1.)) - .06, .0)); return Look(k, .6, 0.); }
  if (m < 15.5) { vec3 b = stand(p, 1.85, 4.35); return Look(painted(vec2(mod(b.x + 2., 1.) * 1.5 - .75, (b.y - .32) * 1.3), hex(0x2a7d8a)), .5, 0.); }
  if (m < 16.5) return Look(mix(hex(0xb8332a), hex(0xf0c04a), mark(abs(fract(p.x * 2.4) - .5) - .1, .02)), .05, .2);
  if (m < 17.5) return Look(hex(0xf0c04a), .1, .2);
  if (m < 18.5) { vec3 f = stand(p, 1.17, 4.75) - vec3(0, .7, .1); vec3 c = hex(0xd8782c); c = mix(c, hex(0x2c1408), mark(line(vec2(abs(f.x) - .12, f.y), vec2(0, -.1), vec2(.03, .12)), .015)); return Look(c, .8, 0.); }
  if (m < 19.5) return Look(hex(0x4a2412), .7, 0.);
  if (m < 20.5) { vec3 q = sit(p, 0); vec3 c = silk(q, hex(0x1f8a78), hex(0xf6cf5c)); if (q.z > 0. && q.y > .78) c = mix(c, hex(0xf2bd45), mark(line(q.xy, vec2(-.06, 1.24), vec2(.3, .98)), .03)); return Look(c, .35, .1); }
  if (m < 21.5) return Look(hex(0xe85a24), .4, .1);
  if (m < 22.5) return Look(face(sit(p, 0), hex(0xf3bd8c), 0), .22, .45);
  if (m < 30.5) { vec3 q = sit(p, 1); vec3 c = silk(q, hex(0x2c4fa0), hex(0xd9c078)); if (q.z > 0. && q.y > .78) c = mix(c, hex(0xf2bd45), mark(line(q.xy, vec2(-.06, 1.24), vec2(.3, .98)), .03)); return Look(c, .35, .1); }
  if (m < 31.5) return Look(hex(0xf2a81c), .4, .1);
  if (m < 32.5) return Look(face(sit(p, 1), hex(0xe2a471), 1), .22, .45);
  if (m < 40.5) return Look(hex(0xc9c6c4) * (.8 + .4 * noise(sit(p, 0) * vec3(50, 6, 50))), .3, .2);
  if (m < 41.5) { vec3 q = sit(p, 0); vec2 u = vec2(atan(q.x, q.z + .001) * 1.7, q.y * 3.6) * 1.6; vec2 g = fract(u) - .5; float t = length(g); vec3 c = hex(0xd8433a); c = mix(c, hex(0xfff0d0), mark(t - .24 - .07 * cos(5. * atan(g.y, g.x)), .01)); c = mix(c, hex(0xf2b02c), mark(t - .08, .01)); return Look(c, .2, .2); }
  if (m < 42.5) return Look(hex(0x6a3a1c) * (.6 + .8 * noise(p * 40.)), .1, .2);
  if (m < 43.5) return Look(mix(hex(0xb5281f), hex(0xf2bd45), mark(abs(fract(atan(sit(p, 1).x, sit(p, 1).z) * 1.27) - .5) - .02, .03)), .4, .1);
  if (m < 44.5) return Look(hex(0xf2b02c), 1., 0.);
  if (m < 45.5) return Look(hex(0xf4f1ea), .1, .5);
  if (m < 50.5) { vec3 t = p - vec3(3.17, 0, 1.02); return Look(mix(hex(0xfafafa), hex(0x2a6fb0), mark(abs(length(t.xz * vec2(1., 1.5)) - .44), .02)), .9, .1); }
  if (m < 51.5) return Look(hex(0xe8c79a), .5, .3);
  if (m < 52.5) { vec2 u = p.xz * 1.6; vec2 q = abs(fract(u) - .5); return Look(mix(hex(0xe9dfc8), hex(0x8a4a2a), mark(abs(q.x + q.y - .36), .03)), .02, .3); }
  if (m < 60.5) return Look(hex(0x1c0f0a), 1., 0.);
  if (m < 61.5) return Look(vec3(1.4), .0, 1.);
  if (m < 62.5) return Look(hex(0xe5a92e), 1., 0.);
  if (m < 70.5) return Look(r > R || p.z > .85 ? hex(0xf4efe2) * (.85 + .3 * noise(p * 14.)) : mix(hex(0xf2e0b4), hex(0x86b9c4), step(p.y, .55)), .02, .2);
  if (m < 71.5) return Look(wood(p, hex(0xd8551e)), .5, 0.);
  if (m < 72.5) { float h = hammer(vec2(a * R * 38., 12.6 - (p.y - WALL + .36) * 33.)); vec3 c = mix(hex(0x1c4f8c), hex(0xf6c64a), mark((h - 1.) / 38., .01)); return Look(mix(c, hex(0xb5281f), step(.165, abs(p.y - WALL + .16))), .15, .1); }
  if (m < 73.5) { vec3 d = stand(p, DOOR, R) - vec3(-.62, .84, .1); d.xz *= turn(-1.2); vec2 u = vec2(d.x - .3, d.y); vec3 c = hex(0xe8651c); c = mix(c, hex(0xf6c64a), mark(abs(max(abs(u.x) - .2, abs(u.y) - .68)), .015)); vec2 q = vec2(u.x, abs(u.y) - .34); c = mix(c, hex(0x2a7d8a), mark(abs(length(q) - .13), .025)); return Look(mix(c, hex(0xf6c64a), mark(length(q) - .04, .01)), .5, 0.); }
  if (m < 74.5) return Look(hex(0xfaf3e2), .02, .5);
  if (m < 75.5) { float t = clamp((p.y - WALL) / (TOP - WALL), 0., 1.); vec3 c = wood(p, hex(0xe0601c)); c = mix(c, hex(0x1f7a5c), mark(abs(t - .16) - .025, .0)); c = mix(c, hex(0xf6c64a), max(mark(abs(t - .21) - .012, .0), mark(abs(t - .11) - .012, .0))); return Look(mix(c, hex(0x2a6fb0), mark(abs(t - .82) - .05, .0)), .5, 0.); }
  if (m < 76.5) return Look(mix(hex(0xd8451a), hex(0xf6c64a), mark(abs(fract(a * 24. / (2. * PI)) - .5) - .12, .02)), .6, 0.);
  if (m < 77.5) { float s = fract(p.y * 2.2 + atan(p.z, abs(p.x) - .98) / (2. * PI)); return Look(mix(hex(0xe08a10), hex(0xffc84a), mark(abs(s - .5) - .08, .02)), 1., 0.); }
  return Look(mix(hex(0xe8981a), hex(0xc93a1c), .75 * mark(abs(fract(p.y * 9.) - .5) - .12, .02)), .9, 0.);
}
#endif
#if SCENE == 1
Look look(vec3 p, float m, vec3 n) {
  if (m < 1.5) return Look(mix(hex(0xfff6e4), hex(0xe2cba6), noise(p * 5.)), .03, .55);
  if (m < 2.5) { float t = smoothstep(.5, 1.2, p.y) * step(p.x, 1.); vec3 c = mix(hex(0xb8743c), hex(0xf3dfc0), p.y < 1.4 ? t : smoothstep(1.32, 1.2, p.x) * .0 + smoothstep(2.12, 2.3, p.y + abs(p.z) * -.6)); return Look(c, .08, .4); }
  if (m < 3.5) return Look(hex(0x5a2a1c), .6, 0.);
  if (m < 4.5) return Look(vec3(1.1), .8, .4);
  if (m < 5.5) return Look(hex(0x1c0f0a), 1., 0.);
  if (m < 6.5) return Look(hex(0x8a7356) * (.75 + .5 * noise(p * 14.)), .45, .1);
  if (m < 7.5) return Look(hex(0x3a2418), .6, 0.);
  if (m < 8.5) {
    vec2 u = vec2(p.x + .06, p.y - .86); float e = min(.52 - abs(u.x), u.y); vec3 c = hex(0xc22c22);
    if (e < .2) c = mix(hex(0x1c4f8c), hex(0xf6c64a), mark((hammer(vec2((e == u.y ? u.x : u.y) * 52. + 160., 13.4 - e * 62.)) - .9) / 52., .008));
    c = mix(c, hex(0xf6e3b0), mark(abs(e - .215), .014));
    vec2 q = u - vec2(0, .4); float t = length(q); c = mix(c, hex(0xf6c64a), mark(abs(t - .13 - .02 * cos(6. * atan(q.y, q.x))), .016)); c = mix(c, hex(0xf6c64a), mark(t - .04, .0));
    return Look(c * (.88 + .24 * noise(p * 50.)), .08, .15);
  }
  if (m < 10.5) return Look(hex(0x7a3a1c), .4, 0.);
  vec3 k = p - vec3(-.06, 1.9, 0); vec3 c = hex(0xdc5f1e) * (.85 + .28 * noise(vec3(p.x * 3., p.y * 22., p.z * 9.)));
  if (k.z > .2 && k.y > -.04 && abs(k.x) < 1.) { c = mix(c, hex(0xf6c64a), mark((hammer(vec2(k.x * 64. + 160., 13. - (k.y + .02) * 60.)) - .9) / 64., .006)); }
  return Look(c, .6, 0.);
}
#endif
#if SCENE == 2
Look look(vec3 p, float m, vec3 n) {
  vec3 base = flavour == 0 ? hex(0xf8ecce) : flavour == 1 ? hex(0x5f78d0) : hex(0xf07c12);
  vec3 one = flavour == 0 ? hex(0xf7b514) : flavour == 1 ? hex(0xffe07a) : hex(0xfff0a8), two = flavour == 0 ? hex(0x7d459f) : flavour == 1 ? hex(0x3b2a86) : hex(0xa8321c);
  vec3 c = base * (.93 + .14 * noise(p * 30.));
  if (p.y > .2) { press(p.xz); if (relief.y > .5) c = mix(relief.y < 1.5 ? one : two, c, smoothstep(.35, .75, relief.x)); }
  return Look(c, .12, .6);
}
#endif
#if SCENE == 3
Look look(vec3 p, float m, vec3 n) {
  if (m < 2.5) { float a = atan(p.z, p.x); vec3 c = hex(0xb85a24) * (.8 + .4 * noise(vec3(p.x * 3., p.y * 26., p.z * 3.))); float y = p.y - .56; if (abs(y) < .2) c = mix(c, hex(0xf6c64a), mark((hammer(vec2(a / (2. * PI) * 16. * 18. + 288., 7. - y * 32.)) - .9) / 34., .012)); return Look(c, .7, 0.); }
  if (m < 3.5) return Look(hex(0xd5dade), 1., 0.);
  if (m < 4.5) return Look(flavour == 0 ? hex(0xf6ecd0) : flavour == 1 ? hex(0x28306a) : hex(0xb5560c), .1, .3);
  if (m < 5.5) return Look(hex(0xfcf5e2), .2, .6);
  if (m < 6.5) return Look(mix(hex(0x3f55b8), hex(0x93a6ea), .55 * noise(p * 9.)), .5, .15);
  if (m < 7.5) return Look(mix(hex(0xf47d0a), hex(0xffb02c), noise(p * 6.)), .9, .5);
  return Look(flavour == 1 ? hex(0x4f9a3a) : hex(0x7fa85a), .4, .4);
}
#endif

const float EXPOSED = SCENE == 2 ? .36 : SCENE == 0 ? .5 : .46;
// ---------- light and camera ----------
vec3 normal(vec3 p) { vec2 e = vec2(1, -1) * .0012; return normalize(e.xyy * map(p + e.xyy).x + e.yyx * map(p + e.yyx).x + e.yxy * map(p + e.yxy).x + e.xxx * map(p + e.xxx).x); }
float shadow(vec3 p, vec3 l, float far) { float s = 1., t = .03; for (int i = 0; i < 48 && t < far; i++) { float d = map(p + l * t).x; s = min(s, 9. * d / t); t += clamp(d, .02, .3); if (s < .004) break; } return smoothstep(0., 1., clamp(s, 0., 1.)); }
float corner(vec3 p, vec3 n) { float o = 0., w = 1.; for (int i = 1; i < 6; i++) { float h = .055 * float(i); o += (h - map(p + n * h).x / .75) * w; w *= .7; } return clamp(1. - 1.5 * o, 0., 1.); }
vec3 lit(vec3 p, vec3 rd, float m, vec3 n) {
  Look k = look(p, m, n);
#if SCENE == 0
  vec3 lamp = vec3(-1.2, 7.5, 6.5) - p, l = normalize(lamp); float far = 7.;
#else
  vec3 l = normalize(vec3(-.45, .85, .6)); float far = 4.;
#endif
  float s = shadow(p + n * .01, l, far), o = corner(p, n), d = dot(n, l), wrapped = clamp((d + k.soft * .5) / (1. + k.soft * .5), 0., 1.);
  vec3 key = vec3(1.28, 1.16, .96) * 2.5 * wrapped * mix(s, 1., k.soft * .3), sky = vec3(.62, .74, .95) * (.55 + .45 * n.y), back = vec3(1., .72, .45) * clamp(.4 - .6 * n.y, 0., 1.) * .55;
  vec3 c = k.tint * (key * .72 + (sky * .85 + back) * o);
  vec3 h = normalize(l - rd), f = reflect(rd, n);
  float gleam = pow(max(dot(n, h), 0.), mix(18., 90., k.shine)) * k.shine * s, rim = pow(1. - max(dot(n, -rd), 0.), 3.5);
  c += gleam * 1.5 * vec3(1., .95, .85) + rim * (.1 + .3 * k.shine) * vec3(1., .93, .8) * o + k.shine * .16 * smoothstep(.2, .9, f.y) * o * vec3(.8, .9, 1.);
#if SCENE == 0
  float beam = exp(-dot(p.xz - vec2(.4, -.6), p.xz - vec2(.4, -.6)) * .16); c *= .8 + .42 * beam;
  c += k.tint * vec3(1.5, .5, .12) * .9 * exp(-3.2 * length(p - vec3(0, .5, .8)));
#endif
  return c;
}
vec4 view(vec2 px) {
  vec2 u = (px - .5 * size) / size.y; vec3 eye, at; float zoom;
#if SCENE == 0
  eye = vec3(0, 2.25, 12.6); at = vec3(0, 2.02, 0); zoom = 2.2;
#elif SCENE == 1
  eye = vec3(.12, 2.7, 13.); at = vec3(.12, 1.42, 0); zoom = 4.05;
#elif SCENE == 2
  eye = vec3(0, 10.6, 5.6); at = vec3(0, 0, .03); zoom = 4.45;
#else
  eye = vec3(0, 5.6, 9.); at = vec3(0, .62, 0); zoom = 4.3;
#endif
  vec3 w = normalize(at - eye), r = normalize(cross(w, vec3(0, 1, 0))), v = cross(r, w), rd = normalize(u.x * r + u.y * v + zoom * w);
  float t = SCENE == 0 ? 5. : 6., m = -1.;
  for (int i = 0; i < 260; i++) { vec2 h = map(eye + rd * t); if (h.x < .0006 * t * .3) { m = h.y; break; } t += h.x; if (t > 40.) break; }
  vec3 p = eye + rd * t;
#if SCENE == 0
  if (m < 0.) { float y = rd.y + .03; vec3 c = mix(hex(0xd9eef6), hex(0x6fb4dc), smoothstep(0., .22, y)); c = mix(c, vec3(1.7), .8 * smoothstep(.55, .72, noise(vec3(rd.xy * vec2(9., 24.), 4.)))); return vec4(c * 1.1, 1.); }
#else
  if (m < 0.) return vec4(0.);
#endif
#if SCENE == 1
  if (m > 8.6 && m < 9.4) { float a = (1. - shadow(p + vec3(0, .01, 0), normalize(vec3(-.12, 1., .16)), 3.)) * .5; return vec4(hex(0x2a1006) * a, a); }
#endif
  return vec4(lit(p, rd, m, normal(p)), 1.);
}
void main() {
  vec4 c = view(gl_FragCoord.xy);
  vec3 x = c.rgb * EXPOSED; x = x * (2.3 * x + .1) / (x * (2.1 * x + .55) + .12);   // a soft film curve
  colour = vec4(pow(clamp(x, 0., 1.), vec3(1. / 2.2)) * (c.a > 0. ? 1. : 0.), c.a);
  if (c.a < 1. && c.a > 0.) colour.rgb = vec3(.16, .07, .03) * c.a;
}

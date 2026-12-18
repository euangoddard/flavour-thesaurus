import { $, component$, sync$, type Signal } from "@qwik.dev/core";
import { useNavigate } from "@qwik.dev/router";
import { wash } from "~/lib/families";
import { drawFood } from "~/lib/foods";
import { classes } from "~/lib/classes";
import { hrefFor } from "~/lib/links";
import { FAMILIES, FLAVOURS } from "~/lib/pairings";

/*
 * Every flavour round a plate. The rim is painted in the families, each
 * flavour taking an equal slice, so names are sized to fit: a flavour's name to
 * its slice, a family's name to its arc, or left out if it would be too small to
 * read (the band still says it when hovered). Flavours in the cupboard sit on the plate as
 * drawings, strings run from each to the flavours it goes with, and a flavour's
 * dot is drawn with its area to scale: one unit for each cupboard flavour it
 * goes with.
 */

const SIZE = 760;
const C = SIZE / 2;
const RIM = 372;
const BAND_OUT = 358;
const BAND_IN = 330;
const LABEL_R = 322;
const DOT_R = 194;
const FOOD_R = 164;
const STEP = 360 / FLAVOURS.length;
const FAMILY_R = (BAND_IN + BAND_OUT) / 2;

const n1 = (v: number) => Math.round(v * 10) / 10;
const rad = (a: number) => (a * Math.PI) / 180;
/** A flavour's name fills about nine tenths of its slice, up to 14px. */
const LABEL_SIZE = n1(Math.min(14, 0.9 * LABEL_R * rad(STEP)));
/** Gaegu in capitals, with 1px letter-spacing: about 0.63 of the size wide, plus 1. */
const familySize = (name: string, arc: number) =>
  n1(Math.min(13.5, ((FAMILY_R * rad(arc) - 4) / name.length - 1) / 0.63));
const SMALLEST_FAMILY = 9;

const at = (r: number, a: number): [number, number] => [
  n1(C + r * Math.cos(rad(a))),
  n1(C + r * Math.sin(rad(a))),
];
/** The angle of a flavour's slice: clockwise from the top, in book order. */
const angleOf = (i: number) => -90 + (i + 0.5) * STEP;

const ring = (r0: number, r1: number, a0: number, a1: number) => {
  const big = a1 - a0 > 180 ? 1 : 0;
  const [o0, o1, i1, i0] = [at(r1, a0), at(r1, a1), at(r0, a1), at(r0, a0)];
  return `M${o0}A${r1} ${r1} 0 ${big} 1 ${o1}L${i1}A${r0} ${r0} 0 ${big} 0 ${i0}Z`;
};

/** An arc for writing along: left to right whichever half of the plate it is on. */
const arcFor = (r: number, a0: number, a1: number) => {
  const mid = (a0 + a1) / 2;
  const bottom = Math.sin(rad(mid)) > 0.05;
  const [s, e] = bottom ? [at(r, a1), at(r, a0)] : [at(r, a0), at(r, a1)];
  return `M${s}A${r} ${r} 0 0 ${bottom ? 0 : 1} ${e}`;
};

const index = new Map(FLAVOURS.map((f, i) => [f.id, i]));

const families = (() => {
  let i = 0;
  return FAMILIES.map((name) => {
    const n = FLAVOURS.filter((f) => f.family === name).length;
    const a0 = -90 + i * STEP;
    i += n;
    return { name, a0, a1: a0 + n * STEP, size: familySize(name, n * STEP) };
  });
})();

/** Lets a modified click (new tab, new window) through; stops a plain one so the router can take it. */
const keepClicksForNewTabs = sync$((e: MouseEvent) => {
  if (!(e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button))
    e.preventDefault();
});

export const Plate = component$<{
  have: string[];
  /** For each flavour that goes with the cupboard, which cupboard flavours it goes with. */
  matches: Record<string, string[]>;
  touched: Signal<string | null>;
}>(({ have, matches, touched }) => {
  const nav = useNavigate();
  const strings = have.flatMap((h) =>
    Object.entries(matches)
      .filter(([, m]) => m.includes(h))
      .map(([id]) => {
        const a = at(FOOD_R - 14, angleOf(index.get(h)!));
        const b = at(DOT_R - 4, angleOf(index.get(id)!));
        const mid: [number, number] = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
        const ctl = [
          n1(mid[0] + (C - mid[0]) * 0.55),
          n1(mid[1] + (C - mid[1]) * 0.55),
        ];
        return { key: `${h}-${id}`, ends: [h, id], d: `M${a}Q${ctl} ${b}` };
      }),
  );
  const live = touched.value !== null;

  return (
    <svg
      class={classes("plate", live && "live")}
      viewBox={`0 0 ${SIZE} ${SIZE + 14}`}
      role="img"
      aria-label={`A plate with the ${FLAVOURS.length} flavours round its rim, by family.${have.length ? ` Strings join the ${have.length} in the cupboard to what they go with.` : ""}`}
    >
      <defs>
        <radialGradient id="plate-light" cx="40%" cy="35%" r="70%">
          <stop offset="0" stop-color="#fffdf8" />
          <stop offset="1" stop-color="#f6efe2" />
        </radialGradient>
        {families.map((f, i) => (
          <path
            key={f.name}
            id={`plate-arc-${i}`}
            d={arcFor(FAMILY_R, f.a0 - 6, f.a1 + 6)}
          />
        ))}
      </defs>

      {/* the plate */}
      <ellipse
        cx={C}
        cy={C + RIM - 4}
        rx={RIM * 0.82}
        ry="14"
        fill="#676976"
        opacity=".14"
      />
      <circle
        cx={C}
        cy={C}
        r={RIM}
        fill="url(#plate-light)"
        stroke="#2a2b2f"
        stroke-width="1.25"
      />
      {families.map((f) => (
        <path
          key={f.name}
          d={ring(BAND_IN, BAND_OUT, f.a0, f.a1)}
          fill={wash(f.name)}
          stroke="#2a2b2f"
          stroke-width="1.1"
          stroke-linejoin="round"
        >
          <title>{f.name}</title>
        </path>
      ))}
      <circle
        cx={C}
        cy={C}
        r={BAND_IN - 6}
        fill="none"
        stroke="#8a8174"
        stroke-width=".8"
        opacity=".6"
      />
      <circle
        cx={C}
        cy={C}
        r={RIM - 5}
        fill="none"
        stroke="#8a8174"
        stroke-width=".6"
        opacity=".5"
      />
      {families.map(
        (f, i) =>
          f.size >= SMALLEST_FAMILY && (
            <text
              key={f.name}
              class="plate-family"
              dominant-baseline="central"
              style={{ fontSize: `${f.size}px` }}
            >
              <textPath
                href={`#plate-arc-${i}`}
                startOffset="50%"
                text-anchor="middle"
              >
                {f.name.toUpperCase()}
              </textPath>
            </text>
          ),
      )}

      {/* strings between the cupboard and what goes with it */}
      <g class="strings">
        {strings.map((s) => (
          <path
            key={s.key}
            d={s.d}
            class={classes(
              "string",
              touched.value !== null && s.ends.includes(touched.value) && "on",
            )}
          />
        ))}
      </g>

      {/* each flavour: a slice to touch, its name, and a dot or its drawing */}
      {FLAVOURS.map((f, i) => {
        const a = angleOf(i);
        const right = Math.cos(rad(a)) >= -0.001;
        const inCupboard = have.includes(f.id);
        const m = matches[f.id]?.length ?? 0;
        const [dx, dy] = at(DOT_R, a);
        const [fx, fy] = at(FOOD_R, a);
        const t = touched.value;
        // the touched flavour, and whatever is at the other end of its strings
        const lit =
          t === f.id ||
          (t !== null && inCupboard && !!matches[t]?.includes(f.id)) ||
          (t !== null && have.includes(t) && !!matches[f.id]?.includes(t));
        const href = inCupboard
          ? hrefFor(have.filter((h) => h !== f.id))
          : hrefFor([...have, f.id]);
        return (
          // A plain <a>, not <Link>: inside an SVG, an anchor's href is an
          // SVGAnimatedString, which <Link> passes to new URL() and breaks.
          <a
            key={f.id}
            href={href}
            onClick$={[
              keepClicksForNewTabs,
              $(
                (e: MouseEvent) =>
                  e.defaultPrevented && nav(href, { scroll: false }),
              ),
            ]}
            class={classes(
              "slot",
              inCupboard && "in",
              m > 0 && "goes",
              m > 0 && m === have.length && have.length > 1 && "all",
              lit && "on",
            )}
            aria-label={
              inCupboard
                ? `Take ${f.name} out of the cupboard`
                : `Add ${f.name}`
            }
            onPointerEnter$={() => (touched.value = f.id)}
            onPointerLeave$={() => (touched.value = null)}
            onFocus$={() => (touched.value = f.id)}
            onBlur$={() => (touched.value = null)}
          >
            <path
              class="hit"
              d={ring(FOOD_R - 22, BAND_IN, a - STEP / 2, a + STEP / 2)}
            />
            <text
              class="plate-label"
              x={right ? C + LABEL_R : C - LABEL_R}
              y={C}
              text-anchor={right ? "end" : "start"}
              dominant-baseline="central"
              style={{ fontSize: `${LABEL_SIZE}px` }}
              transform={`rotate(${n1(right ? a : a + 180)} ${C} ${C})`}
            >
              {f.name}
            </text>
            {inCupboard ? (
              <g
                class="on-plate"
                transform={`translate(${n1(fx - 19)} ${n1(fy - 19)}) scale(.95)`}
                dangerouslySetInnerHTML={drawFood(f.id)}
              />
            ) : m > 0 ? (
              <circle
                cx={dx}
                cy={dy}
                r={n1(3.4 * Math.sqrt(m))}
                fill={wash(f.family)}
                stroke="#2a2b2f"
                stroke-width="1.1"
              />
            ) : (
              <circle cx={dx} cy={dy} r="1.8" fill="#8a8174" opacity=".55" />
            )}
            {m > 0 && m === have.length && have.length > 1 && (
              <circle
                cx={dx}
                cy={dy}
                r={n1(3.4 * Math.sqrt(m) + 4)}
                fill="none"
                stroke="#b23a38"
                stroke-width="1.3"
              />
            )}
          </a>
        );
      })}

      {have.length === 0 && (
        <text
          class="plate-hint"
          x={C}
          y={C}
          text-anchor="middle"
          dominant-baseline="central"
        >
          Pick a flavour from the rim
        </text>
      )}
    </svg>
  );
});

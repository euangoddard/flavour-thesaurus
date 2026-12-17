import { component$ } from "@qwik.dev/core";
import { drawFood } from "~/lib/foods";
import { classes } from "~/lib/classes";

/** A hand-drawn flavour, as its own small SVG. */
export const Food = component$<{ id: string; size?: number; class?: string }>(
  ({ id, size = 40, class: cls }) => (
    <svg
      class={classes("food", cls)}
      viewBox="0 0 40 40"
      width={size}
      height={size}
      aria-hidden="true"
      dangerouslySetInnerHTML={drawFood(id)}
    />
  ),
);

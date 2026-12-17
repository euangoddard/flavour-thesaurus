/**
 * Joins class names into one string. On SVG elements, Qwik doesn't always
 * update a class given as an array after a client-side navigation, so SVG
 * classes are given as plain strings.
 */
export const classes = (...names: (string | false | null | undefined)[]) => names.filter(Boolean).join(" ");

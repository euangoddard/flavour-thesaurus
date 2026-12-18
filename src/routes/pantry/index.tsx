import { component$ } from "@qwik.dev/core";
import { Link, type DocumentHead } from "@qwik.dev/router";
import { Food } from "~/components/food";
import { wash } from "~/lib/families";
import { FAMILIES, FLAVOURS } from "~/lib/pairings";
import { shareMeta, SITE } from "~/lib/share";

/** Every flavour, drawn, by family. */
export default component$(() => (
  <div class="page">
    <header class="top">
      <h1>The pantry</h1>
      <p class="hand red">
        All {FLAVOURS.length} flavours, drawn. Pick one to see what goes with it.
      </p>
    </header>
    <div class="pantry">
      {FAMILIES.map((family) => (
        <section class="sheet" key={family}>
          <div class="cap">
            <h2>
              <span class="swatch" style={{ background: wash(family) }} />{" "}
              {family}
            </h2>
          </div>
          <ul>
            {FLAVOURS.filter((f) => f.family === family).map((f) => (
              <li key={f.id}>
                <Link href={`/?have=${f.id}`}>
                  <Food id={f.id} size={64} />
                  <span>{f.name}</span>
                </Link>
              </li>
            ))}
          </ul>
        </section>
      ))}
    </div>
    <footer>
      <Link href="/">Back to the cupboard</Link>
    </footer>
  </div>
));

export const head: DocumentHead = ({ url }) => ({
  title: "The pantry",
  meta: shareMeta(
    url,
    `The pantry · ${SITE}`,
    `All ${FLAVOURS.length} flavours, drawn, by family.`,
  ),
});

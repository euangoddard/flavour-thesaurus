import { component$, Slot } from "@qwik.dev/core";
import type { RequestHandler } from "@qwik.dev/router";

/**
 * Every page is a pure function of its URL, so Cloudflare's edge can keep it. `max-age=0` makes browsers
 * revalidate, so a deploy shows up straight away; `s-maxage` is how long the edge may serve its copy
 * (purge the cache after a deploy to skip the wait).
 */
export const onGet: RequestHandler = ({ cacheControl }) => {
  cacheControl({
    public: true,
    maxAge: 0,
    sMaxAge: 86400,
    staleWhileRevalidate: 604800,
  });
};

export default component$(() => <Slot />);

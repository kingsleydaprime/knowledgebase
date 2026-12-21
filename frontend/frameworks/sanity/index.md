# Sanity

## What Sanity is

**Sanity is a headless CMS: a place where people write and manage a website's content, separate from the website's code.** Your app fetches that content with Sanity's own query language, GROQ.

It is a hosted document store with a query language of its own and a schema that doubles as the editing UI. What a headless CMS is for, and how to model content in any of them, is in [[frontend/03-state-and-data/03-content-modeling-and-headless-cms|Content Modelling and the Headless CMS]]. Read that first if you've never modelled content before.

## What you'll be able to do

By the end you'll be able to:

- set up a Sanity project, run the Studio and write schemas in JavaScript;
- query content with GROQ, including joins with `->`, projections and parameters;
- render Portable Text and images from Sanity's CDN;
- fetch Sanity content in a Next.js app and revalidate pages when an editor publishes.

## Lessons

0. [[frontend/frameworks/sanity/00-introduction|00 — Introduction to Sanity]]: what Sanity is, why content is kept separate from presentation, the route through this subject, and what to have ready before 01.
1. [[frontend/frameworks/sanity/01-installing-and-setting-up-sanity|01 — Installing and Setting Up Sanity]]: creating a project and a dataset, running the Studio locally, an API token kept out of the browser, and a first document fetched from a script. *Coming soon.*
2. [[frontend/frameworks/sanity/02-the-sanity-model|02 — The Sanity Model]]: projects, datasets and the API version that's a date, schemas as JS, `useCdn` and when it must be `false`, singletons as convention, `required()` is a form check, not a constraint, the embedded Studio
3. [[frontend/frameworks/sanity/03-groq|03 — GROQ]]: the three parts of every query, `->` as the entire join story, the projection is the optimisation, parameters vs. injection, conditional filters, `count()` and pagination
4. [[frontend/frameworks/sanity/04-portable-text-and-images|04 — Portable Text and Images]]: why rich text isn't HTML, blocks/spans/marks/`markDefs` indirection, the four renderer buckets, asset references, hotspots, the URL builder, stacking two CDNs
5. [[frontend/frameworks/sanity/05-sanity-in-a-next-app|05 — Sanity in a Next.js App]]: fetching with `next-sanity`, caching by tag, a webhook that revalidates the page when an editor publishes, and TypeGen types in the components. *Coming soon.*
6. [[frontend/frameworks/sanity/06-previews-and-visual-editing|06 — Previews and Visual Editing]]: draft mode, the Presentation tool, editing a page while seeing it, and keeping drafts out of the public site. *Coming soon.*

## The one idea

**Sanity is a hosted document database whose schema is written in JavaScript and generates its own admin UI.** It has no opinion about presentation — that split is what "headless" means, and everything else follows from it.

Three consequences worth holding onto:

- **Your schema is three artifacts at once** — validation, the editor's form, and the only documentation a non-technical editor will ever read. A skipped `description` is an instruction never delivered.
- **`required()` is enforced by the Studio, not the API.** Anything written by a script or a migration can violate it. Guard in the query with `defined()`.
- **The projection, not the filter, is where query performance lives.** GROQ returns the shape you ask for; ask for less.

## More Sanity in the project notes

The munakalati project notes use Sanity against real code: 16 document types, 24 queries, and 434 posts migrated in from Wix, with the Wix-to-Sanity migration as the harder half.

## Related
- [[frontend/03-state-and-data/03-content-modeling-and-headless-cms|content modelling and headless CMS]] — the concepts this implements
- [[frontend/frameworks/next/index|Next.js]] — the framework it's usually paired with
- [[frontend/frameworks/index|Frontend Frameworks]]

## About this subject

- **Level:** beginner to intermediate; it builds on the intermediate lesson Content Modelling and the Headless CMS.
- **Not covered yet:** lessons 01 (set-up), 05 (Sanity in a Next.js App) and 06 (Previews and Visual Editing).

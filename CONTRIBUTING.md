# Contributing

This repository is a read-only mirror. The AWS Quick team develops and reviews skills in an internal repository and syncs approved changes here, so pull requests opened here are closed. To report a problem with a skill or request a new one, [open an issue](https://github.com/Amazon-Quick/amazon-quick-official-catalog/issues).

## Owner labels: first-party vs third-party

Every catalog item shows an owner on its card and detail page in AWS Quick, as a
"By …" line (for example "By AWS" or "By Salesforce, Inc."). The label is **data,
not something the UI hardcodes**: AWS Quick reads each item's `author` and shows it
verbatim. The Owner filter on the catalog's Browse all page is built the same way,
from the distinct authors of the loaded items.

Follow one convention so first-party items read consistently:

- **First-party / internal items MUST set `author: AWS` explicitly.**

  - **Skills** — add the `author` line to the `SKILL.md` frontmatter:

    ```yaml
    author: AWS
    ```

  - **Plugins** — set `author.name` in `plugin.json`:

    ```json
    "author": { "name": "AWS" }
    ```

  Do **not** rely on omitting the author. An item with no `author` falls back to the
  AWS Quick UI's current default, which is **"Amazon"**, so an author-less item renders
  **"By Amazon"** — not what we want. Set `author: AWS` explicitly on every first-party
  item.

- **Third-party items keep their real company name.** Set `author` to the publisher's
  name exactly, for example `"Salesforce, Inc."` or `"Verisk Analytics"`. Never relabel
  a third-party item as `AWS`, and never relabel a first-party item with a partner's
  name.

The schema notes that `Amazon`, `AWS`, `Amazon Web Services`, and `AWS Quick` all
mark a first-party item. Use `AWS` for all first-party items so the label is uniform
across the catalog.

## Changes to a published plugin

AWS Quick updates the skills of an installed plugin, but it doesn't apply connector changes to it, because the customer fills each connector slot at install, and it never removes a skill from it. So once a plugin is published, a change can't add or remove a connector slot, change a slot's `type` or `required`, or drop a skill from the plugin. It can edit a slot's `label` or `description`, add skills, and move a skill to a new path. Within one plugin, every slot has its own `key` and its own `type`. A plugin that needs different connectors or fewer skills is published as a new plugin.

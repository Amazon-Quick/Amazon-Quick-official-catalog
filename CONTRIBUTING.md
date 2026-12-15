# Contributing

This repository is a read-only mirror. The AWS Quick team develops and reviews skills in an internal repository and syncs approved changes here, so pull requests opened here are closed. To report a problem with a skill or request a new one, [open an issue](https://github.com/Amazon-Quick/amazon-quick-official-catalog/issues).

## Changes to a published plugin

AWS Quick updates the skills of an installed plugin, but it doesn't apply connector changes to it, because the customer fills each connector slot at install, and it never removes a skill from it. So once a plugin is published, a change can't add or remove a connector slot, change a slot's `type` or `required`, or drop a skill from the plugin. It can edit a slot's `label` or `description`, add skills, and move a skill to a new path. Within one plugin, every slot has its own `key` and its own `type`. A plugin that needs different connectors or fewer skills is published as a new plugin.

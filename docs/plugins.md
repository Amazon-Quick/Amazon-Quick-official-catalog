---
title: What are plugins?
description: How an AWS Quick plugin bundles skills and the connector they share, when to install a plugin instead of a single skill, and how a plugin's connectors work.
---

# What are plugins?

Some jobs take more than one skill. A sales development representative researches leads, analyzes competitors, writes outreach, follows up, and drafts proposals, and every one of those skills reads the same mailbox. Installing each skill and connecting each one to Outlook takes time, and a team that sets them up one by one ends up with different setups. In AWS Quick, a [plugin](https://docs.aws.amazon.com/quick/latest/userguide/working-with-plugins.html) bundles the capabilities a role, team, or task needs, so installing it sets up every capability in one step. In this post, you learn what a plugin contains, when to install one, and how its connectors work.

## What a plugin contains

A plugin in AWS Quick can bundle agents, skills, connectors, and flows, up to 50 of them in total. The plugins in this catalog bundle skills and the connectors those skills use. Each one has a `plugin.json` file that lists the skills it installs and a slot for each connector they need. Figure 1 shows Sales Development (Outlook), which lists six sales skills and one required connector, Microsoft Outlook, that every skill shares.

![The Sales Development (Outlook) plugin's skills and its Outlook connector, beside what installing the plugin does.](assets/images/plugin-anatomy.png)

*Figure 1: The Sales Development (Outlook) plugin, and what installing it does*

The plugin refers to its skills rather than copying them. Every skill in a catalog plugin is also in the catalog on its own, so you can install one skill without the rest. Some plugins come in versions for different tools. For example, Sales Development (Outlook) and Sales Development (Gmail) install the same kind of skills for two mailboxes.

## When to install a plugin

Install a plugin when you do a whole job that it covers, or when you want everyone on a team to start from the same setup. Install a single skill when you need only one task, such as converting Markdown to Word. A plugin installs only the capabilities it contains, and AWS Quick suggests adding a single capability on its own rather than building a plugin around it.

Catalog plugins cover roles such as sales development, scrum leads, technical program managers, engineering leads, people operations, and executive strategy. Others cover industries such as oil and gas, power and utilities, clinical research, and healthcare payer quality. Partners publish plugins too. Salesforce, Inc. publishes Tableau, Informatica, and Salesforce for Sales, and Verisk Analytics publishes Verisk Underwriting Intelligence. To see every plugin, [search the catalog](skill-catalog.md) and filter by **Plugin**.

## How a plugin's connectors work

A connector slot names the kind of connector the plugin's skills use, such as Microsoft Outlook, Slack, QuickBooks, or Tableau. It also says whether the skills need that connector or can work without it. When you install the plugin, AWS Quick asks you to choose an existing connector or create one for each slot, and then you choose **Continue to install plugin**.

Sharing a plugin never shares anyone's sign-in. Each person who installs it signs in to its connectors with their own account, so a skill reads only the mail, files, or records that person can already reach. You connect once, and every skill in the plugin uses that connection.

A catalog plugin's slots take only connectors that are built into AWS Quick. If a skill in the plugin also needs a remote MCP server or a local connector, set that up separately, as the skill's page describes.

## After you install a plugin

An installed plugin stays in sync with its owner's published version, so it updates when a new version is published. To change one for your team, duplicate it, and the copy is yours to edit and share. When you uninstall a plugin, Quick removes the capabilities it installed, except a capability you installed separately or one that another plugin you have also uses. Your administrator can restrict plugins, and sharing them, through custom permissions.

## Next steps

To add a plugin to AWS Quick, follow [How to install skills or plugins in Quick?](install.md). To learn what each skill in a plugin needs to run, read [What are skills?](getting-started.md). For the full set of plugin actions, such as publishing and sharing your own, see [Plugins](https://docs.aws.amazon.com/quick/latest/userguide/working-with-plugins.html) in the AWS Quick User Guide.

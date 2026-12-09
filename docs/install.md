---
title: How to install skills or plugins in Quick?
description: Install a skill or plugin from the AWS Quick Official Catalog directly in AWS Quick, connect what it needs, and keep it up to date.
---

# How to install skills or plugins in Quick?

Every skill and plugin in this catalog is already in AWS Quick, so you don't download or copy anything from this site. You install it from **Customize** in Quick, and it's ready in your next conversation. Skills and plugins install the same way, so one set of steps covers both.

## Prerequisites

You need an AWS Quick account and access to the **Customize** menu. You can sign up at [aws.com/quick](https://aws.com/quick), or use the account your organization set up, as [What is AWS Quick?](https://docs.aws.amazon.com/quick/latest/userguide/what-is.html) describes. Install from AWS Quick on a computer. The iOS and Android app runs the skills you've installed, but you add and manage them on a computer ([feature availability on mobile](https://docs.aws.amazon.com/quick/latest/userguide/mobile-feature-availability.html)).

## Install a skill or plugin

Start from **Discover**, which lists what AWS Quick and its partners publish beside what your organization shares.

1. In AWS Quick, choose **Customize**, and then choose **Discover**.

   ![The Discover tab in Customize, with sections to browse by industry, role, and capability type.](assets/images/install-discover.png)

   *Figure 1: The Discover tab in AWS Quick*

1. Scroll to the **Official** section, and then choose **Browse all**. The page opens on official skills, the same ones this catalog lists. The source menu switches between **Official** and **My organization**.

   ![The Browse all page in AWS Quick with the source menu open on Official, above cards that each have a plus button.](assets/images/install-official-catalog.png)

   *Figure 2: Official skills on the Browse all page*

1. To find one, search by name, or filter by industry, role, or owner. To see plugins instead, change **Skills** to **Plugins**.

1. Choose the **+** button on its card to install it right away, or choose the card to open its details page and then choose **Install**.

The **Skills** and **Plugins** tabs in **Customize** each have their own **Browse all** button, which opens the same page with that type already chosen.

A plugin's details page lists the skills and connectors it includes. Installing the plugin installs every skill in it at once. For what a plugin contains, see [What are plugins?](plugins.md).

## Connect what it needs

A skill points to the connectors it uses rather than containing them. A plugin's details page in Quick lists its connectors under **Capabilities** and marks the ones it requires. You can install the plugin first and set up anything that's missing afterward. To see what a single skill connects to, find it with [Search the catalog](skill-catalog.md), and its page lists those connectors. You sign in to each connector with your own account.

To add a connector, choose **Customize**, and then choose **Connectors**. Some connectors appear only after you, or an administrator who shares them with you, add them in AWS Quick on the web. For setup steps for each application, see [Integration-specific guides](https://docs.aws.amazon.com/quick/latest/userguide/integration-guides.html).

## Use and update what you installed

To use a skill, ask for the task in your own words, or name the skill in your message. Quick loads a skill when your request matches its description, as [What are skills?](getting-started.md) explains.

A skill or plugin you install from the catalog stays linked to the published version, so you get fixes without installing it again. If you want to change one for your own work, duplicate it, and the copy is yours to edit. The copy stops receiving catalog updates.

Your administrator decides what's available in your account. Through [custom permissions](https://docs.aws.amazon.com/quick/latest/userguide/working-with-skills.html#skill-admin-controls), an administrator can restrict skills, plugins, or sharing them. If you can't find **Customize** or a catalog item, ask your administrator.

## Next steps

To find a skill for your work, [search the catalog](skill-catalog.md). For every action on the **Skills** page, such as sharing and disabling skills, see [Teach agents with skills](https://docs.aws.amazon.com/quick/latest/userguide/working-with-skills.html) in the AWS Quick User Guide. To build your own skill to the same standard as the catalog, read [How to build production skills](build-skills.md).

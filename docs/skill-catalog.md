---
title: Search the catalog
description: Search every skill and plugin in the AWS Quick Official Catalog by keyword, and filter by type, role, industry, publisher, or connector.
---

# Search the catalog

Search finds words in a skill's or plugin's name, description, connectors, and instructions. Search for the task, such as "status update", or for the tool it works with, such as "Outlook", and narrow the results with the filters. Choose a result to read it here, and choose **Back to results** to return to your search. To add what you find to AWS Quick, see [How to install skills or plugins in Quick?](install.md).

<div class="catalog-search" markdown="0">
  <link href="pagefind/pagefind-component-ui.css" rel="stylesheet">
  <script src="pagefind/pagefind-component-ui.js" type="module"></script>
  <script src="assets/javascripts/catalog-search.js" type="module"></script>
  <pagefind-config faceted excerpt-length="24" bundle-path="/Amazon-Quick-official-catalog/pagefind/" base-url="/Amazon-Quick-official-catalog/"></pagefind-config>
  <pagefind-input placeholder="Search skills and plugins"></pagefind-input>
  <div class="catalog-filters">
    <pagefind-filter-dropdown filter="type" label="Type" sort="alphabetical" hide-clear></pagefind-filter-dropdown>
    <pagefind-filter-dropdown filter="role" label="Role" sort="alphabetical" hide-clear></pagefind-filter-dropdown>
    <pagefind-filter-dropdown filter="industry" label="Industry" sort="alphabetical" hide-clear></pagefind-filter-dropdown>
    <pagefind-filter-dropdown filter="publisher" label="Publisher" sort="count-desc" hide-clear></pagefind-filter-dropdown>
    <pagefind-filter-dropdown filter="connector" label="Connector" sort="count-desc" hide-clear></pagefind-filter-dropdown>
    <button id="catalog-clear" class="catalog-button catalog-button--text catalog-clear" type="button" disabled>Clear filters</button>
  </div>
  <pagefind-summary></pagefind-summary>
  <ul id="catalog-results" class="catalog-results"></ul>
  <button id="catalog-more" class="md-button" type="button" hidden>Show more</button>
  <dialog id="catalog-panel" class="catalog-panel" aria-label="Catalog item">
    <div class="catalog-panel-bar">
      <button class="catalog-button catalog-button--text" type="button" data-catalog-close>← Back to results</button>
      <a id="catalog-panel-link" class="md-button" href="">Open as a page</a>
    </div>
    <div id="catalog-panel-body" class="catalog-panel-body"></div>
  </dialog>
</div>

Search matches words, not meaning, so a search for "invoice" finds skills that mention invoices but not one that only says "billing". Try the words a skill would use for its task.

## Browse the catalog

Every skill and plugin is also listed here, under its role or its industry.

{{ skill_catalog() }}

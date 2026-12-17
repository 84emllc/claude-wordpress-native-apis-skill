---
name: wordpress-native-apis
description: Use when writing or reviewing PHP for a WordPress plugin or theme, especially before building any custom implementation of something WordPress core already provides -- admin list tables, settings screens, options, caching, queries, scheduled jobs, file handling, email, REST endpoints, rewrite rules, roles/capabilities, and more. Also covers block themes, where core's block library gets checked before any custom block is built. Prefer the native WordPress API over hand-rolled code.
---

# Prefer native WordPress APIs

Use the WordPress core API before writing custom code. Core ships tested, secure, accessible, and i18n-ready implementations for most common tasks. Rolling your own duplicates work, misses edge cases, and breaks WordPress conventions other developers rely on.

## Before building anything custom

Stop and check whether core already covers it:

1. Is there a core class, function, or API for this task? Search the relevant area (admin UI, HTTP, scheduling, options, queries, files).
2. If yes, extend or call it. Do not reimplement it.
3. If core covers it partially, extend the core class or filter its output rather than starting from scratch.
4. Only write a fully custom implementation when core genuinely does not fit, and say so explicitly in the PR description.

When in doubt, the answer is to use core.

### The same rule applies to blocks

This skill is about PHP APIs, but the identical failure happens one layer up, in block themes: a custom block gets built for something core already ships as a block. It is the more expensive version of the mistake, because a custom block also reimplements the accessibility, keyboard behaviour and editing experience that core maintains.

Before building a custom block, read `wp-includes/blocks/` in the WordPress version the project actually runs. Core's block library grows every release, so a block added recently will not be in an agent's training data. WordPress 7.1 alone added `core/tabs` (with `core/tab-list`, `core/tab-panels` and `core/tab-panel`) and `core/playlist` (with `core/playlist-track`); 6.9 added `core/accordion`. Tabs and accordions are the two components most often rebuilt as custom blocks, and on current core both ship natively with the keyboard and ARIA behaviour already handled.

The same goes for block supports: 7.1 added `states`, which generates scoped CSS from per-instance state styles declared in a block's own attributes, covering pseudo-states such as `:hover` and responsive states such as `@mobile`. The styling cascade is the other skill's territory, but check what core supports before hand-writing the stylesheet.

A custom block is justified by behaviour or managed data core has no block for. It is never justified by styling, and never by preferring a different editing UI.

The full decision model, block variation registration, and the rule that content is edited on the canvas rather than in Inspector fields, are in the `wordpress-7-blocks-patterns-best-practices` skill.

## The WP_List_Table case

Any admin screen that lists records (logs, entries, reports, queue items) must extend `WP_List_Table`. Do not hand-roll table markup, pagination, sorting, bulk actions, search, or column toggles. `WP_List_Table` provides all of these and matches the rest of wp-admin.

Wrong: a custom `<table>` with manual `LIMIT`/`OFFSET` pagination and custom query string handling.

Right: a class extending `WP_List_Table` that implements `get_columns()`, `prepare_items()`, `column_default()`, and `get_sortable_columns()`, with pagination handled by `set_pagination_args()`.

Caveat: core treats `WP_List_Table` as a private admin API, so it can change between releases without a backward-compatibility guarantee. Verify how the installed core marks it rather than assuming: as of WordPress 7.1 the class docblock in `wp-admin/includes/class-wp-list-table.php` carries no `@access private` tag, and the private signal is that the class ships under `wp-admin/includes/`, loads only in admin context, and is instantiated through the underscore-prefixed `_get_list_table()`. For plugins distributed to arbitrary sites, copy the class into the plugin (the approach core documentation recommends) rather than extending core's copy directly; for site-owned code, extending directly is fine, but re-check list screens after core upgrades.

## Common reinventions and their native replacement

| Task | Use this, not a custom build |
| --- | --- |
| Admin list tables with pagination/sorting/bulk actions | `WP_List_Table` |
| Settings/options screens | Settings API: `register_setting`, `add_settings_section`, `add_settings_field` |
| Reading/writing options | `get_option`, `update_option`, `delete_option` |
| Caching expensive results | Transients: `get_transient`, `set_transient`; object cache: `wp_cache_*` |
| Database queries on posts/terms/users | `WP_Query`, `get_posts`, `WP_Term_Query`, `WP_User_Query` |
| Raw custom-table queries | `$wpdb->prepare` (never string-concatenate values) |
| Schema creation/changes | `dbDelta` |
| Outbound HTTP requests | `wp_remote_get`, `wp_remote_post`, `wp_remote_request` (not cURL) |
| Scheduled/recurring jobs and background processing | Action Scheduler by default (`as_schedule_recurring_action` for cron-like cadence, `as_schedule_single_action( time(), ... )` for one-shot at-now jobs). Avoid `as_enqueue_async_action`: async actions show up in the AS admin with no scheduled time, which makes operator triage and replay harder. WP-Cron (`wp_schedule_event`, `wp_schedule_single_event`) only for light, low-stakes scheduling |
| Reading/writing files | `WP_Filesystem` |
| File uploads | `wp_handle_upload`, `media_handle_upload` |
| Sending email | `wp_mail` |
| AJAX endpoints | `wp_ajax_*` / `wp_ajax_nopriv_*` hooks |
| New API endpoints | REST API: `register_rest_route` |
| Custom URLs / routing | Rewrite API: `add_rewrite_rule`, `add_rewrite_endpoint` |
| Pagination links on front end | `paginate_links` |
| Error handling/passing | `WP_Error` |
| Roles and capabilities | `add_role`, `add_cap`, `current_user_can` |
| Date formatting/timezones | `wp_date`, `date_i18n`, `current_time` |
| Enqueuing scripts/styles | `wp_enqueue_script` / `wp_enqueue_style` with dependencies and version |
| Localizing strings | `__()`, `_e()`, `esc_html__`, `_n()` |
| List/dropdown of users, categories, pages | `wp_dropdown_users`, `wp_dropdown_categories`, `wp_dropdown_pages` -- pages and HIERARCHICAL post types only: `wp_dropdown_pages` wraps `get_pages()`, which returns `false` for a non-hierarchical post type, so the `<select>` renders nothing at all. For a non-hierarchical CPT, use `get_posts()` plus a hand-built escaped `<select>` instead. Re-verified on WordPress 7.1, by source and at runtime; check the installed `get_pages()` source if working against a different core version. |
| Metadata storage | `add_post_meta`, `update_user_meta`, `*_term_meta` |
| Tooltips and toggletips | `wp_get_tooltip` (hover/focus) and `wp_get_toggletip` (click to reveal), both in `wp-includes/general-template.php`. They return the button and popover markup with the accessible label, unique id and ARIA wiring already handled. Added in WordPress 7.1. A hand-rolled tooltip is the classic case of reimplementing accessibility core maintains, so check the installed core version before writing one |
| Detecting a sitemap request | `is_sitemap()`, added in WordPress 7.1, rather than pattern-matching `REQUEST_URI` for `sitemap.xml` |
| Registering and rendering SVG icon sets | Icons API (`wp-includes/icons.php`): `wp_register_icon_collection`, `wp_register_icon`, `wp_get_icon`. Added in WordPress 7.1, so it postdates most agents' training data, and hand-rolled SVG sprite maps and inline icon helpers are the usual reinvention. Check the installed core version before relying on it |
| Custom fields in the post or site editor inspector and Quick Edit, or row/bulk actions in the editor's DataViews screens, for a post type | Entity Fields API (`wp-includes/entity-fields.php`: `wp_register_entity_fields`, `wp_update_entity_fields`, `wp_unregister_entity_fields`, on the `wp_entity_fields_api_init` action) and Entity Actions API (`wp-includes/entity-actions.php`: `wp_register_entity_actions`, `wp_unregister_entity_actions`, on `wp_entity_actions_api_init`). Each pairs a PHP declaration with a JS script module for the callbacks. Added in WordPress 7.2, so older sites need the previous `PluginDocumentSettingPanel` path. Read the file docblocks for the definition shapes |
| Truncating a slug to a maximum length | `wp_truncate_slug( $slug, $length = 200 )` (`wp-includes/formatting.php`), which cuts percent-encoded non-ASCII slugs on a character boundary where a plain `substr()` splits an encoded sequence. Added in WordPress 7.2 as the replacement for the deprecated `_truncate_post_slug()`. Core marks it `@access private`, so guard with `function_exists()` and re-check after core upgrades |
| Media queries for the theme's responsive breakpoints | `wp_get_viewport_media_queries( $viewport_settings = null, $options = array() )` (`wp-includes/global-styles-and-settings.php`), which returns the `@mobile` and `@tablet` queries (plus `@desktop` with `include_desktop`) for the viewport settings passed in, rather than hardcoding pixel breakpoints. With no argument it returns the core defaults (480px, 782px), so pass the theme's settings: `wp_get_viewport_media_queries( wp_get_global_settings( array( 'viewport' ) ) )`. Added in WordPress 7.2 |
| Advertising extra HTTP methods to cross-origin REST requests | The `rest_allowed_cors_methods` filter (`wp-includes/rest-api.php`, `$allow_methods`, `$request`), rather than sending your own `Access-Control-Allow-Methods` header. Added in WordPress 7.2 |
| Letting AI agents and other Abilities API clients query posts, users or settings | Core abilities `core/content-query`, `core/users-query` and `core/settings-get` (`wp-includes/abilities/`). A custom post type or setting is only reachable after opting in with `show_in_abilities` on `register_post_type` or `register_setting` (default false; never for settings holding secrets). Register a custom ability with `wp_register_ability` only for what these do not cover. Added in WordPress 7.2 |

## Vetted libraries can beat core

Native-first does not mean core-only. A widely adopted, well-maintained library is the right choice when it is genuinely more reliable or capable than the core equivalent for the task.

Action Scheduler is the standard example. It ships with WooCommerce and many other plugins, runs jobs through a real queue with retries and an admin view, and does not depend on site traffic to fire the way WP-Cron does. Default to it for background and scheduled work, and fall back to WP-Cron only when the job is light and infrequent enough that Action Scheduler would be over-engineering.

When reaching for a library over core, it should be one that is actively maintained, widely used, and already present or trivial to add. If it is not already in the project, adding it is a dependency change: propose it and get approval rather than silently pulling it in. Note the choice and reason in the PR.

## When custom is justified

Custom code is acceptable when core has no equivalent, the core implementation cannot be extended to meet the requirement, or the core path carries a real performance or security cost for the specific case. In those cases, follow core conventions and naming, and note the reason in the PR.

Do not write custom code to avoid reading core documentation. And never recall how core behaves from memory -- verify against the actual installed core source before relying on a claim about its behavior.

## Related skills

Load these when they are installed:

- `wordpress-7-blocks-patterns-best-practices`: core block, block variation, pattern or custom block.
- `wp-plugin-development`: plugin structure, security and release.
- `wp-rest-api`: details of registering and securing a route.
- `wp-performance`: measuring before adding a cache or changing a query.

# Shopify plugin — plan 459

The [active plan](../../specs/plans/active/459-plugin-shopify.md) lives in the
Wormation `specs` checkout. This repository owns the [SDK inventory](ENDPOINTS.md)
and [generated operation mapping](OPERATIONS.md).

## Coverage decisions

Use saved Admin and public Storefront tokens. OAuth installation, refresh and
private Storefront headers require capabilities outside this plugin.
Storefront token creation/listing and gift card creation are blocked because
Wormation cannot capture those Shopify secrets before returning the response
to the guest. The same restrictions apply to advanced requests. Shopify may
deny legacy REST operations based on the app type, version, plan or scopes.

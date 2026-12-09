# subscription.py — Phase 4: record the bct demo subscription in Athera ERP (run by subscription.sh in `odoo shell`).
# Idempotent: products by default_code, customer by name, instance by slug, contract by instance.
# `env` is provided by odoo shell.

PRODUCTS = [("ATH-ERP", "Athera Odoo ERP"), ("ATH-INSIGHT", "Athera Insight"), ("ATH-ANALYTICS", "Athera Analytics")]

Product = env["product.product"]
products = Product
for code, name in PRODUCTS:
    product = Product.search([("default_code", "=", code)], limit=1)
    if not product:
        # Price list not decided yet: products start at 0 (DECISIONS: fee ignored for the demo).
        product = Product.create({
            "name": name, "default_code": code, "type": "service", "lst_price": 0.0, "sale_ok": True,
            "athera_license_type": "subscription", "athera_period": "monthly",
        })
    products |= product

partner = env["res.partner"].search([("name", "=", "PT BCT"), ("is_company", "=", True)], limit=1) or env[
    "res.partner"
].create({"name": "PT BCT", "is_company": True, "country_id": env.ref("base.id").id, "customer_rank": 1})

Instance = env["athera.client.instance"]
instance = Instance.search([("slug", "=", "bct")], limit=1) or Instance.create({
    "slug": "bct", "partner_id": partner.id, "mode": "shared", "db_names": "bct_prod",
    "domains": "bct.athera-digital.com",
    "modules": "athera_base, athera_gl_tb, l10n_id, contacts, sale_management, purchase, stock, stock_account, account",
    "repo_url": "https://github.com/athera-digital/athera-client-bct", "status": "active",
})

sub = env["athera.subscription"].search([("instance_id", "=", instance.id)], limit=1)
if not sub:
    sub = env["athera.subscription"].create({
        "partner_id": partner.id, "instance_id": instance.id,
        "line_ids": [(0, 0, {"product_id": p.id, "price_unit": 0.0, "period": "monthly"}) for p in products],
    })
if sub.state == "draft":
    sub.action_activate()
env.cr.commit()
print("subscription:", sub.name, sub.state, instance.slug, [(l.product_id.default_code, l.price_unit) for l in sub.line_ids])

# Dedicated client image: athera-odoo base + this client's custom addons (odoo/addons).
# Built by CI only when odoo/addons has a module; shared-mode clients run on odoo-shared and need no image.
FROM ghcr.io/athera-digital/athera-odoo:20.0-0.1.0@sha256:5ff7baf87c78d15b4b8b9a820e064c29e9c6d58d45761c3f0bd219046bcf6546

COPY odoo/addons /mnt/extra-addons
COPY odoo/odoo.conf /etc/odoo/odoo.conf

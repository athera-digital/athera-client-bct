# Demo seed for PT BCT (bct_prod). Runs inside `odoo shell` (see seed.sh), with `env` in scope.
# Fictitious data 1 Jan - 30 Nov 2026: opening balance, master data, sales (order -> delivery -> invoice
# -> payment), purchases (order -> receipt -> bill -> payment), expense bills, payroll, depreciation,
# loan, VAT settlement, periodic inventory closing, plus planted audit anomalies for Analytics.
# Deterministic (fixed random seed). Runs once: marker system parameter `athera_demo.bct_seeded`.
import datetime as dt
import random

MARKER = "athera_demo.bct_seeded"
START, END = dt.date(2026, 1, 1), dt.date(2026, 11, 30)
rnd = random.Random(20260101)

env = env(context=dict(env.context, tracking_disable=True, mail_create_nolog=True, mail_notrack=True))  # noqa: F821
ICP = env["ir.config_parameter"].sudo()
company = env.company


def acc(code):
    account = env["account.account"].search([("code", "=", code)], limit=1)
    assert account, f"account {code} missing"
    return account


def journal(code):
    return env["account.journal"].search([("code", "=", code), ("company_id", "=", company.id)], limit=1)


def month_end(year, month):
    nxt = dt.date(year + (month == 12), month % 12 + 1, 1)
    return nxt - dt.timedelta(days=1)


def workday(day):
    while day.weekday() >= 5:
        day -= dt.timedelta(days=1)
    return day


def first_workday(day):
    while day.weekday() >= 5:
        day += dt.timedelta(days=1)
    return day


def rand_workday(year, month, lo=1, hi=None):
    hi = hi or month_end(year, month).day
    days = [dt.date(year, month, d) for d in range(lo, hi + 1) if dt.date(year, month, d).weekday() < 5]
    return rnd.choice(days)


def entry(date, ref, lines, jcode="MISC"):
    """Post a journal entry; lines = [(account_code, debit, credit, label, partner)]."""
    move = env["account.move"].create(
        {
            "move_type": "entry",
            "journal_id": journal(jcode).id,
            "date": date,
            "ref": ref,
            "line_ids": [
                (0, 0, {"account_id": acc(c).id, "debit": d, "credit": k, "name": label, "partner_id": p and p.id})
                for c, d, k, label, p in lines
            ],
        }
    )
    move.action_post()
    return move


def pay(moves, date):
    env["account.payment.register"].with_context(active_model="account.move", active_ids=moves.ids).create(
        {"payment_date": date, "journal_id": journal("BNK1").id}
    )._create_payments()


def backdate_picking(picking, date):
    when = dt.datetime.combine(date, dt.time(9, 0))
    picking.write({"scheduled_date": when, "date_deadline": when})
    picking.move_ids.write({"date": when})
    picking.move_ids.move_line_ids.write({"date": when})
    picking.write({"date_done": when})


def validate_picking(picking, date):
    for move in picking.move_ids:
        move.quantity = move.product_uom_qty
    picking.move_ids.picked = True
    picking.with_context(skip_backorder=True, skip_sms=True).button_validate()
    backdate_picking(picking, date)


if ICP.get_str(MARKER):
    print("seed: already done on", ICP.get_str(MARKER))
else:
    # ---- configuration -------------------------------------------------------------------------
    bank = journal("BNK1")
    # Payments post straight to the bank account (no outstanding account / statement matching in the demo).
    for line in bank.inbound_payment_method_line_ids | bank.outbound_payment_method_line_ids:
        line.payment_account_id = bank.default_account_id
    term30 = env.ref("account.account_payment_term_30days")
    sale_tax = company.account_sale_tax_id
    purchase_tax = company.account_purchase_tax_id
    goods = env.ref("product.product_category_goods", raise_if_not_found=False) or env["product.category"].search(
        [("name", "=", "Goods")], limit=1
    )
    stock_loc = env["stock.warehouse"].search([("company_id", "=", company.id)], limit=1).lot_stock_id

    # ---- master data ---------------------------------------------------------------------------
    jkt = env.ref("base.id")
    customers = env["res.partner"].create(
        [
            {"name": n, "is_company": True, "city": c, "country_id": jkt.id, "property_payment_term_id": term30.id}
            for n, c in [
                ("PT Arunika Solusi Digital", "Jakarta"),
                ("PT Bentang Karya Mandiri", "Bandung"),
                ("CV Cahaya Abadi Teknik", "Surabaya"),
                ("PT Dirga Logistik Nusantara", "Jakarta"),
                ("PT Elang Samudra Retail", "Medan"),
                ("CV Fajar Kreatif Media", "Yogyakarta"),
                ("PT Gemilang Agro Lestari", "Semarang"),
                ("PT Harmoni Edukasi Indonesia", "Depok"),
                ("PT Indah Kencana Properti", "Tangerang"),
                ("CV Jaya Makmur Sentosa", "Malang"),
                ("PT Kirana Farma Sejahtera", "Bekasi"),
                ("PT Lintas Data Persada", "Jakarta"),
                ("CV Mitra Usaha Bersama", "Solo"),
                ("PT Nusa Kopi Nusantara", "Denpasar"),
                ("PT Orbit Klinik Sehat", "Bogor"),
            ]
        ]
    )
    goods_vendors = env["res.partner"].create(
        [
            {"name": n, "is_company": True, "city": c, "country_id": jkt.id, "property_supplier_payment_term_id": term30.id}
            for n, c in [
                ("PT Sinar Komputindo Distribusi", "Jakarta"),
                ("PT Tirta Elektronik Global", "Batam"),
                ("CV Usaha Jaringan Prima", "Jakarta"),
                ("PT Vektor Aksesori Indonesia", "Tangerang"),
                ("PT Wahana Perangkat Lunak", "Bandung"),
            ]
        ]
    )
    landlord, power, internet = env["res.partner"].create(
        [
            {"name": "CV Graha Sentosa (sewa kantor)", "is_company": True, "country_id": jkt.id},
            {"name": "PT Daya Energi Mandiri (listrik)", "is_company": True, "country_id": jkt.id},
            {"name": "PT Jaringan Data Prima (internet)", "is_company": True, "country_id": jkt.id},
        ]
    )

    storable = [  # name, cost, price, opening qty, vendor index
        ("Laptop Bisnis 14 inci", 9_500_000, 12_900_000, 30, 0),
        ("Laptop Desain 16 inci", 18_000_000, 23_500_000, 12, 0),
        ("Monitor 24 inci", 1_900_000, 2_650_000, 40, 1),
        ("Monitor 27 inci 4K", 4_200_000, 5_600_000, 20, 1),
        ("Mini PC Kantor", 5_600_000, 7_400_000, 15, 0),
        ("Router Kantor", 1_250_000, 1_850_000, 35, 2),
        ("Access Point WiFi 6", 1_450_000, 2_100_000, 50, 2),
        ("Switch 24 Port", 3_100_000, 4_250_000, 12, 2),
        ("Kabel LAN Cat6 (box)", 1_050_000, 1_500_000, 25, 2),
        ("UPS 1200VA", 1_600_000, 2_250_000, 20, 1),
        ("Printer Laser", 2_800_000, 3_750_000, 14, 1),
        ("Keyboard + Mouse Wireless", 320_000, 495_000, 120, 3),
        ("Headset Konferensi", 650_000, 950_000, 60, 3),
        ("Webcam Full HD", 480_000, 725_000, 70, 3),
    ]
    services = [  # name, price
        ("Jasa Instalasi Jaringan", 3_500_000),
        ("Jasa Setup Perangkat (per unit)", 350_000),
        ("Kontrak Maintenance Bulanan", 4_500_000),
        ("Lisensi Software Kantor (per user/tahun)", 1_650_000),
        ("Desain Grafis & Branding", 7_500_000),
        ("Pelatihan IT (per sesi)", 2_750_000),
    ]
    goods_products = env["product.product"]
    vendor_of = {}
    for name, cost, price, _qty, vi in storable:
        p = env["product.product"].create(
            {
                "name": name,
                "type": "consu",
                "is_storable": True,
                "categ_id": goods.id,
                "standard_price": cost,
                "list_price": price,
                "taxes_id": [(6, 0, sale_tax.ids)],
                "supplier_taxes_id": [(6, 0, purchase_tax.ids)],
                "seller_ids": [(0, 0, {"partner_id": goods_vendors[vi].id, "price": cost})],
            }
        )
        goods_products |= p
        vendor_of[p.id] = goods_vendors[vi]
    service_products = env["product.product"].create(
        [
            {"name": n, "type": "service", "list_price": price, "taxes_id": [(6, 0, sale_tax.ids)]}
            for n, price in services
        ]
    )
    costs = {p.id: storable[i][1] for i, p in enumerate(goods_products)}

    # ---- opening balance 1 Jan 2026 ------------------------------------------------------------
    opening_qty = {p.id: storable[i][3] for i, p in enumerate(goods_products)}
    for p in goods_products:
        env["stock.quant"].with_context(inventory_mode=True).create(
            {"product_id": p.id, "location_id": stock_loc.id, "inventory_quantity": opening_qty[p.id]}
        ).action_apply_inventory()
    env["stock.move"].search([("is_inventory", "=", True)]).write({"date": dt.datetime(2026, 1, 1, 8, 0)})
    inventory_value = sum(opening_qty[pid] * costs[pid] for pid in opening_qty)
    fixed = [  # asset account, accumulated depreciation account, expense account, cost, months life, months used
        ("12210310", "12281310", "67100040", 480_000_000, 96, 24),
        ("12210400", "12281400", "67100060", 192_000_000, 48, 12),
        ("12210420", "12281420", "67100080", 72_000_000, 48, 18),
        ("12210500", "12281500", "67100100", 96_000_000, 48, 6),
    ]
    opening = [
        ("11110001", 15_000_000, 0, "Saldo awal kas", False),
        ("11120004", 1_250_000_000, 0, "Saldo awal bank", False),
        ("11300180", inventory_value, 0, "Saldo awal persediaan", False),
    ]
    for asset, accum, _exp, cost, life, used in fixed:
        opening.append((asset, cost, 0, "Saldo awal aset tetap", False))
        opening.append((accum, 0, round(cost / life) * used, "Saldo awal akumulasi penyusutan", False))
    opening.append(("22110010", 0, 300_000_000, "Saldo awal pinjaman bank", False))
    opening.append(("31100020", 0, 1_000_000_000, "Modal disetor", False))
    debit = sum(line[1] for line in opening)
    credit = sum(line[2] for line in opening)
    opening.append(("31510010", 0, debit - credit, "Saldo laba ditahan", False))
    entry(START, "Saldo awal 2026", opening)

    # ---- events by month -----------------------------------------------------------------------
    stock = dict(opening_qty)
    invoices_to_pay = []  # (pay date, invoice)
    bills_to_pay = []
    first_of_month_qty = dict(stock)

    def sell(date, partner, lines, deliver=True, invoice=True):
        so = env["sale.order"].create(
            {
                "partner_id": partner.id,
                "date_order": dt.datetime.combine(date, dt.time(10, 0)),
                "order_line": [(0, 0, {"product_id": p.id, "product_uom_qty": q}) for p, q in lines],
            }
        )
        so.action_confirm()
        so.date_order = dt.datetime.combine(date, dt.time(10, 0))
        if deliver:
            for picking in so.picking_ids:
                validate_picking(picking, date)
            for p, q in lines:
                if p.is_storable:
                    stock[p.id] -= q
        if not invoice:
            return so, None
        inv = so._create_invoices()
        inv.invoice_date = date
        inv.action_post()
        return so, inv

    def buy(date, vendor, lines, bill_ref):
        po = env["purchase.order"].create(
            {
                "partner_id": vendor.id,
                "date_order": dt.datetime.combine(date, dt.time(9, 0)),
                "order_line": [
                    (0, 0, {"product_id": p.id, "product_qty": q, "price_unit": costs[p.id]}) for p, q in lines
                ],
            }
        )
        po.button_confirm()
        po.write({"date_approve": dt.datetime.combine(date, dt.time(9, 0))})
        receive = date + dt.timedelta(days=rnd.randint(2, 5))
        for picking in po.picking_ids:
            validate_picking(picking, receive)
        for p, q in lines:
            stock[p.id] += q
        po.action_create_invoice()
        bill = po.invoice_ids
        bill.write({"invoice_date": receive, "ref": bill_ref})
        bill.action_post()
        return bill, receive

    def expense_bill(date, vendor, account_code, amount, label, ref, tax=True):
        bill = env["account.move"].create(
            {
                "move_type": "in_invoice",
                "partner_id": vendor.id,
                "invoice_date": date,
                "ref": ref,
                "invoice_line_ids": [
                    (
                        0,
                        0,
                        {
                            "name": label,
                            "account_id": acc(account_code).id,
                            "price_unit": amount,
                            "tax_ids": [(6, 0, purchase_tax.ids if tax else [])],
                        },
                    )
                ],
            }
        )
        bill.action_post()
        return bill

    loan_balance = 300_000_000
    bill_no = 1000
    for month in range(1, 12):
        year = 2026
        last = month_end(year, month)
        # sales
        for _ in range(rnd.randint(20, 28)):
            date = rand_workday(year, month)
            partner = rnd.choice(customers)
            lines = []
            for p in rnd.sample(list(goods_products), rnd.randint(1, 3)):
                q = rnd.randint(1, 6 if costs[p.id] > 3_000_000 else 15)
                if stock[p.id] - q >= 0:
                    lines.append((p, q))
            if rnd.random() < 0.6:
                lines.append((rnd.choice(service_products), rnd.randint(1, 4)))
            if not lines:
                continue
            uninvoiced = month == 11 and date.day > 24 and rnd.random() < 0.5
            _so, inv = sell(date, partner, lines, invoice=not uninvoiced)
            if inv:
                late = rnd.random() < 0.12 and month in (7, 8, 9)
                pay_date = workday(date + dt.timedelta(days=rnd.randint(12, 45)))
                if not late and pay_date <= END:
                    invoices_to_pay.append((pay_date, inv))
        # a quotation never confirmed (pipeline)
        env["sale.order"].create(
            {
                "partner_id": rnd.choice(customers).id,
                "date_order": dt.datetime.combine(rand_workday(year, month), dt.time(11, 0)),
                "order_line": [(0, 0, {"product_id": rnd.choice(service_products).id, "product_uom_qty": 2})],
            }
        )
        # credit note every second month
        if month % 2 == 0:
            posted = env["account.move"].search(
                [("move_type", "=", "out_invoice"), ("state", "=", "posted"), ("invoice_date", ">=", dt.date(year, month, 1))],
                limit=1,
            )
            if posted:
                refund = env["account.move.reversal"].with_context(active_model="account.move", active_ids=posted.ids).create(
                    {"date": workday(last - dt.timedelta(days=3)), "reason": "Retur barang rusak", "journal_id": posted.journal_id.id}
                )
                refund_move = env["account.move"].browse(refund.refund_moves()["res_id"])
                refund_move.invoice_line_ids[:1].quantity = 1
                refund_move.invoice_line_ids[1:].unlink()
                refund_move.action_post()
        # replenish goods below their opening level
        by_vendor = {}
        for p in goods_products:
            if stock[p.id] < opening_qty[p.id] * 0.6:
                by_vendor.setdefault(vendor_of[p.id], []).append((p, opening_qty[p.id] - stock[p.id]))
        for vendor, lines in by_vendor.items():
            bill_no += 1
            bill, receive = buy(rand_workday(year, month, 3, 20), vendor, lines, f"SUP-{bill_no}")
            bills_to_pay.append((workday(receive + dt.timedelta(days=rnd.randint(20, 35))), bill))
        # operating bills
        rent = expense_bill(first_workday(dt.date(year, month, 1)), landlord, "65110042", 25_000_000, f"Sewa kantor {month:02d}/2026", f"SEWA-{month:02d}26")
        bills_to_pay.append((first_workday(dt.date(year, month, 5)), rent))
        elec = expense_bill(rand_workday(year, month, 3, 8), power, "63110020", rnd.randint(42, 63) * 100_000, "Listrik kantor", f"PLN-{month:02d}26")
        bills_to_pay.append((workday(dt.date(year, month, 18)), elec))
        net = expense_bill(rand_workday(year, month, 3, 8), internet, "63110010", 2_750_000, "Internet dedicated", f"NET-{month:02d}26")
        bills_to_pay.append((workday(dt.date(year, month, 20)), net))
        # payroll (last workday), PPh 21 + BPJS paid on the 10th of the next month
        pay_day = workday(last)
        gross, bpjs = rnd.randint(1180, 1260) * 100_000, 6_400_000
        pph21 = round(gross * 0.04)
        entry(
            pay_day,
            f"Gaji {month:02d}/2026",
            [
                ("61100010", gross, 0, "Gaji karyawan", False),
                ("61100060", bpjs, 0, "BPJS ditanggung perusahaan", False),
                ("21210010", 0, pph21, "Utang PPh 21", False),
                ("25110020", 0, bpjs, "Utang BPJS", False),
                ("11120004", 0, gross - pph21, "Transfer gaji", False),
            ],
        )
        if month < 11:
            remit = first_workday(dt.date(year, month + 1, 10))
            entry(
                remit,
                f"Setor PPh 21 & BPJS {month:02d}/2026",
                [("21210010", pph21, 0, "Setor PPh 21", False), ("25110020", bpjs, 0, "Bayar BPJS", False), ("11120004", 0, pph21 + bpjs, "Bank", False)],
            )
        # depreciation
        dep = []
        for _asset, accum, expense, cost, life, _used in fixed:
            amount = round(cost / life)
            dep += [(expense, amount, 0, "Penyusutan", False), (accum, 0, amount, "Akumulasi penyusutan", False)]
        entry(last, f"Penyusutan {month:02d}/2026", dep)
        # loan instalment + interest, bank charges, interest income
        interest = round(loan_balance * 0.11 / 12)
        entry(
            workday(dt.date(year, month, 25)),
            f"Angsuran pinjaman {month:02d}/2026",
            [("22110010", 12_500_000, 0, "Pokok pinjaman", False), ("91100010", interest, 0, "Bunga pinjaman", False), ("11120004", 0, 12_500_000 + interest, "Bank", False)],
        )
        loan_balance -= 12_500_000
        fee = rnd.randint(15, 35) * 10_000
        entry(last, f"Biaya bank {month:02d}/2026", [("65110020", fee, 0, "Biaya administrasi bank", False), ("11120004", 0, fee, "Bank", False)])
        jasa = rnd.randint(9, 21) * 100_000
        entry(last, f"Jasa giro {month:02d}/2026", [("11120004", jasa, 0, "Bank", False), ("81100010", 0, jasa, "Jasa giro", False)])
        # payments due this month (chronological)
        for pay_date, inv in sorted(invoices_to_pay, key=lambda x: x[0]):
            if pay_date <= last and inv.payment_state in ("not_paid", "partial"):
                pay(inv, pay_date)
        for pay_date, bill in sorted(bills_to_pay, key=lambda x: x[0]):
            if pay_date <= last and bill.payment_state in ("not_paid", "partial"):
                pay(bill, pay_date)
        # periodic inventory closing: value change of the month against COGS
        change = sum((stock[pid] - first_of_month_qty[pid]) * costs[pid] for pid in stock)
        if change:
            entry(
                last,
                f"Penutupan persediaan {month:02d}/2026",
                [("11300180", max(change, 0), max(-change, 0), "Mutasi persediaan", False), ("51000010", max(-change, 0), max(change, 0), "HPP periodik", False)],
            )
        first_of_month_qty = dict(stock)
        # VAT settlement of the month on the 15th of the next month: output VAT - input VAT
        if month < 11:
            tax_accounts = (sale_tax | purchase_tax).invoice_repartition_line_ids.account_id
            groups = env["account.move.line"]._read_group(
                [("account_id", "in", tax_accounts.ids), ("parent_state", "=", "posted"), ("date", "<=", last)],
                ["account_id"],
                ["balance:sum"],
            )
            settle, total = [], 0
            for account, bal in groups:
                if round(bal):
                    code = account.code
                    settle.append((code, max(-bal, 0), max(bal, 0), "Kompensasi PPN", False))
                    total += bal
            if settle:
                settle.append(("11120004", max(total, 0), max(-total, 0), "Setor PPN", False))
                entry(first_workday(dt.date(year, month + 1, 15)), f"Setor PPN masa {month:02d}/2026", settle)

    # ---- planted anomalies (for Analytics journal testing) -------------------------------------
    entry(dt.date(2026, 6, 14), "Penerimaan lain-lain", [("11120004", 50_000_000, 0, "Penerimaan lain-lain", False), ("81100040", 0, 50_000_000, "Pendapatan lain-lain", False)])  # Sunday, round
    entry(dt.date(2026, 9, 30), "Fee konsultan", [("65110030", 100_000_000, 0, "Fee konsultan", False), ("11120004", 0, 100_000_000, "Bank", False)])  # round, period end
    entry(dt.date(2026, 11, 30), "Penyesuaian akhir periode", [("11210050", 75_000_000, 0, "Pendapatan akrual", False), ("41000010", 0, 75_000_000, "Penjualan", False)])  # cut-off
    entry(dt.date(2026, 8, 22), "", [("66110000", 3_750_000, 0, "", False), ("11110001", 0, 3_750_000, "", False)])  # Saturday, no description
    entry(dt.date(2026, 10, 7), "Penjualan tunai", [("11110001", 12_500_000, 0, "Kas", False), ("41000010", 0, 12_500_000, "Penjualan tanpa faktur", False)])  # unusual pair
    dup_vendor = goods_vendors[3]
    for ref in ("SUP-DUP-0712", "SUP-DUP-0712A"):  # same vendor, date and amount, different reference
        expense_bill(dt.date(2026, 7, 13), dup_vendor, "66110190", 8_640_000, "Pembelian aksesori", ref)

    ICP.set_str(MARKER, str(dt.date.today()))
    env.cr.commit()
    print("seed: done")

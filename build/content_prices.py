"""The price list for running a client's online shop, in English.

Why it exists: Axon Trade runs online shops for clients, and one of them (hockey24.de) shares an
owner with Axon Trade. A price between related parties has to be the price strangers would have
agreed, in Denmark and in Germany. That only holds if the stranger's price is public and dated,
so this page is the price every client pays, with no private rates.

Source: Decision #292 of 23 September 2026 (the commercial model), and Lead's ruling of
9 October 2026 accepting the three defaults the draft of 4 October asked about: what "revenue"
means, that the 7 % applies only to the part above one million, and that there are no setup,
licence or notice fees.

PRICES_VALID_FROM is the day the page goes live, never an earlier one. While it is None the page
is written in this file but not built, linked or listed in the sitemap: the session that publishes
sets the date to the day of the push, in ISO form and in words, and only then is the page built.

English only for now. German and Danish versions are written anew from the meaning under mandate
M-018 (Decision #281), never translated sentence by sentence, and only on Lead's release.
"""

# (iso date, the date in words) — set by the publishing session to the day of the push.
PRICES_VALID_FROM = ("2026-10-18", "18 October 2026")

PRICES_EN = [
    ("h2", "The running fee"),
    ("p", "<b>10 % of your shop's revenue.</b> That is the whole running fee."),
    ("ul", [
        "<b>No monthly minimum.</b> In a month with no sales, you pay nothing.",
        "<b>Above 1 million EUR of revenue in a year, the rate falls to 7 %</b> on every euro "
        "beyond the first million. The first million is always charged at 10 %, so crossing the "
        "line never makes the fee drop suddenly. This is part of the price, not a discount to "
        "negotiate: the more your shop grows, the smaller our share.",
    ]),
    ("note", "Revenue means the shop's sales after refunds, excluding VAT and excluding the "
             "shipping charged to the customer. It is read from the shop's own sales report, so "
             "you can check every invoice against it."),
    ("h2", "Building the shop"),
    ("p", "A new shop, or the rebuild of an existing one, is priced on its own. You choose one of "
          "two ways to pay for it:"),
    ("ul", [
        "<b>In phases.</b> Each phase has a fixed price, agreed before it starts. After any phase "
        "you may stop, keep everything built so far, and owe nothing more.",
        "<b>Nothing up front.</b> The running fee is then 15 % instead of 10 % until the agreed "
        "price of the build has been covered. From the month after that, it is 10 %.",
    ]),
    ("h2", "What is not in the price"),
    ("ul", [
        "<b>No shares.</b> We take no stake in your company. We are your service provider, not "
        "your co-owner.",
        "<b>No other fees.</b> No setup fee, no licence fee and no notice fee. What is on this page "
        "is everything you pay us.",
    ]),
    ("h2", "The same price for everyone"),
    ("p", "Every client pays from this list. There are no private rates, including for companies "
          "that share an owner with Axon Trade ApS."),
]

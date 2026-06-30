import os, random, json
random.seed(42)

OUT = "/home/claude/project/data/docs"
os.makedirs(OUT, exist_ok=True)

# ---------- Building blocks ----------
acts = [
 ("Internal Revenue Code Section 162", "Trade or Business Expenses",
  "allows taxpayers to deduct ordinary and necessary expenses paid or incurred in carrying on a trade or business."),
 ("Internal Revenue Code Section 401(k)", "Cash or Deferred Arrangements",
  "permits employees to elect to defer a portion of their compensation into a qualified retirement plan on a pre-tax basis."),
 ("Internal Revenue Code Section 1031", "Like-Kind Exchanges",
  "allows deferral of capital gains tax when business or investment property is exchanged for similar property."),
 ("Internal Revenue Code Section 179", "Election to Expense Certain Depreciable Assets",
  "permits taxpayers to immediately expense the cost of qualifying property rather than depreciating it over time."),
 ("Internal Revenue Code Section 501(c)(3)", "Tax-Exempt Organizations",
  "exempts certain charitable, religious, educational, and scientific organizations from federal income tax."),
 ("Internal Revenue Code Section 6662", "Accuracy-Related Penalty",
  "imposes a penalty on underpayments attributable to negligence, substantial understatement, or disregard of rules."),
 ("Internal Revenue Code Section 7201", "Attempt to Evade or Defeat Tax",
  "establishes criminal liability for willfully attempting to evade or defeat any tax imposed by the Code."),
 ("Tax Cuts and Jobs Act of 2017 (TCJA)", "Individual and Corporate Tax Reform",
  "lowered corporate tax rates, nearly doubled the standard deduction, and capped the state and local tax deduction."),
 ("American Rescue Plan Act of 2021", "Pandemic Relief Tax Provisions",
  "expanded the Child Tax Credit, extended unemployment tax exclusions, and provided recovery rebates."),
 ("Inflation Reduction Act of 2022", "Energy Credits and Corporate Minimum Tax",
  "introduced a 15% corporate alternative minimum tax and expanded clean energy tax credits."),
 ("Foreign Account Tax Compliance Act (FATCA)", "Foreign Asset Reporting",
  "requires U.S. taxpayers to report foreign financial assets and foreign institutions to report U.S. account holders."),
 ("Bank Secrecy Act", "Report of Foreign Bank and Financial Accounts (FBAR)",
  "requires U.S. persons with foreign financial accounts exceeding $10,000 to file annual FBAR reports."),
 ("Affordable Care Act - Net Investment Income Tax", "Section 1411",
  "imposes a 3.8% surtax on net investment income for higher-income taxpayers."),
 ("Internal Revenue Code Section 199A", "Qualified Business Income Deduction",
  "allows owners of pass-through businesses to deduct up to 20% of qualified business income."),
 ("Internal Revenue Code Section 6501", "Limitations on Assessment and Collection",
  "generally requires the IRS to assess additional tax within three years of the filing of a return."),
 ("Internal Revenue Code Section 11", "Corporate Tax Rate",
  "imposes a flat 21% federal income tax rate on C corporation taxable income."),
 ("Employee Retention Credit (ERC) Provisions", "CARES Act Section 2301",
  "provided a refundable payroll tax credit for employers who retained employees during COVID-19 disruptions."),
 ("Internal Revenue Code Section 6321", "Lien for Taxes",
  "creates a federal tax lien on all property and rights to property of a taxpayer who fails to pay tax after demand."),
 ("Internal Revenue Code Section 7623", "Whistleblower Awards",
  "authorizes the IRS to pay awards to individuals who report substantial tax underpayments."),
 ("Estate and Gift Tax - Section 2001", "Unified Transfer Tax",
  "imposes a tax on the transfer of property by a decedent's estate, applying a unified credit and exemption amount."),
]

courts = [
 ("U.S. Tax Court", "Reasonable Compensation Dispute",
  "Petitioner, a closely-held S corporation, paid its sole shareholder-employee a modest salary and large distributions. The Commissioner reclassified a portion of distributions as wages subject to employment tax, asserting the compensation was unreasonably low relative to services performed. The Tax Court applied a multi-factor analysis including comparable industry salaries, employee qualifications, and complexity of the business, ultimately sustaining a partial reclassification."),
 ("U.S. Court of Appeals, Ninth Circuit", "Worker Classification Dispute",
  "The appellant company classified delivery drivers as independent contractors. The IRS argued for employee status under the common-law control test, focusing on behavioral control, financial control, and the relationship of the parties. The Circuit Court affirmed the Tax Court's finding that the degree of control exercised over schedules and methods supported employee classification."),
 ("U.S. Tax Court", "Charitable Contribution Substantiation",
  "Taxpayer claimed a large noncash charitable deduction for donated real property without obtaining a qualified appraisal as required by Treasury Regulations. The court disallowed the deduction in full, holding that strict compliance with substantiation requirements is mandatory regardless of the donation's legitimacy."),
 ("U.S. District Court, Southern District of New York", "FBAR Willfulness Penalty",
  "The government sought willful FBAR penalties against a taxpayer who failed to report a foreign bank account for several years. The court found that recklessness in failing to review tax return questions about foreign accounts satisfied the willfulness standard, upholding penalties of 50% of the account's high balance."),
 ("U.S. Tax Court", "Section 1031 Exchange Timing", 
  "Taxpayer attempted a like-kind exchange but failed to identify replacement property within the 45-day identification window. The court strictly applied the statutory deadlines, disallowing deferral treatment and requiring recognition of the entire realized gain."),
 ("U.S. Supreme Court", "Economic Substance Doctrine",
  "The Court addressed whether a transaction lacking economic substance beyond tax benefits could be respected for tax purposes. Applying the codified economic substance doctrine, the Court held that a transaction must have both objective economic effect and a subjective non-tax business purpose to be respected."),
 ("U.S. Tax Court", "Innocent Spouse Relief",
  "A taxpayer sought relief from joint and several liability for understated tax attributable to her former spouse's unreported income. The court evaluated knowledge, financial hardship, and the equities of the situation, granting partial relief under Section 6015(f)."),
 ("U.S. Court of Appeals, Fifth Circuit", "Captive Insurance Arrangement",
  "The IRS challenged deductions for premiums paid to a captive insurance company owned by the taxpayer's family, asserting the arrangement lacked genuine risk shifting and risk distribution. The Circuit Court agreed the arrangement did not constitute bona fide insurance for tax purposes."),
 ("U.S. Tax Court", "Hobby Loss Determination",
  "Taxpayer reported consistent losses from a horse breeding activity over multiple years. Applying the nine factors under Treasury Regulation 1.183-2, the court found the activity lacked a profit motive and disallowed losses in excess of income from the activity."),
 ("U.S. Tax Court", "Conservation Easement Valuation",
  "Taxpayer claimed a charitable deduction for a conservation easement based on an appraisal using the before-and-after valuation method. The court rejected the appraiser's highest-and-best-use assumptions as speculative and substantially reduced the allowed deduction."),
 ("U.S. Court of Appeals, Second Circuit", "Transfer Pricing Adjustment",
  "The Commissioner reallocated income between related multinational entities under Section 482, asserting the controlled transactions were not conducted at arm's length. The court upheld the adjustment, finding the taxpayer's comparable selection methodology unreliable."),
 ("U.S. Tax Court", "Passive Activity Loss Limitation",
  "Taxpayer claimed real estate professional status to deduct rental losses against ordinary income. The court found the taxpayer failed to satisfy the material participation and 750-hour requirements, disallowing the losses under the passive activity rules."),
 ("U.S. District Court, Northern District of California", "Tax Shelter Promoter Penalty",
  "The government sought penalties against a promoter of an abusive tax shelter involving inflated basis transactions. The court found the promoter made gross valuation misstatements and imposed penalties under Section 6700."),
 ("U.S. Tax Court", "Cryptocurrency Reporting Compliance",
  "Taxpayer failed to report gains from cryptocurrency transactions, arguing uncertainty in the tax treatment of digital assets. The court held that established property transaction principles apply to virtual currency and sustained the deficiency and accuracy-related penalty."),
 ("U.S. Court of Appeals, Eleventh Circuit", "Trust Fund Recovery Penalty",
  "A corporate officer was assessed a trust fund recovery penalty for unpaid payroll taxes. The court examined whether the officer was a 'responsible person' with the authority to direct payment of withheld taxes, affirming liability based on check-signing authority."),
 ("U.S. Tax Court", "Qualified Business Income Deduction Eligibility",
  "Taxpayer's consulting business was challenged as a specified service trade or business ineligible for the full Section 199A deduction. The court analyzed the nature of services provided and limited the deduction based on taxable income thresholds."),
 ("U.S. Tax Court", "Research Credit Documentation",
  "Taxpayer claimed research tax credits under Section 41 without contemporaneous documentation linking expenses to qualified research activities. The court applied the Cohan rule to estimate a reduced allowable credit amount."),
 ("U.S. Court of Appeals, Sixth Circuit", "Statute of Limitations on Assessment",
  "The IRS assessed additional tax beyond the standard three-year period, asserting a substantial omission of gross income justified the extended six-year limitations period. The court agreed the omission exceeded 25% of reported gross income."),
 ("U.S. Tax Court", "Employee Retention Credit Eligibility",
  "Taxpayer claimed the Employee Retention Credit asserting a partial suspension of operations due to government orders. The court scrutinized the nexus between the order and the claimed suspension, disallowing credits where the connection was insufficiently supported."),
 ("U.S. Tax Court", "Deductibility of Legal Settlement Payments",
  "Taxpayer deducted a settlement payment as an ordinary business expense. The IRS argued the payment was a nondeductible fine or penalty. The court examined the underlying nature of the claim and allowed partial deduction for compensatory, non-punitive components."),
]

povs = [
 ("Practitioner Perspective", "Reasonable Compensation Planning",
  "From a tax planning standpoint, S corporation owners should benchmark officer compensation against industry salary surveys to mitigate reclassification risk. Documenting the rationale for compensation levels contemporaneously strengthens the taxpayer's position in any subsequent IRS examination."),
 ("Practitioner Perspective", "Worker Classification Risk Management",
  "Businesses relying on independent contractors should periodically review engagement terms against the IRS twenty-factor test and applicable state tests, since misclassification exposure includes back employment taxes, penalties, and potential state unemployment insurance liability."),
 ("Practitioner Perspective", "Charitable Giving Compliance",
  "Taxpayers planning significant noncash charitable contributions should engage qualified appraisers early and ensure Form 8283 is properly completed, as courts have consistently denied deductions for failure to strictly comply with substantiation rules."),
 ("Practitioner Perspective", "FBAR and Foreign Account Disclosure",
  "Taxpayers with previously unreported foreign accounts should consider available IRS voluntary disclosure programs, as willfulness determinations turn heavily on whether the taxpayer reviewed and understood tax return disclosure questions."),
 ("Practitioner Perspective", "Like-Kind Exchange Timing Discipline",
  "Given the strict 45-day identification and 180-day exchange deadlines under Section 1031, taxpayers should engage a qualified intermediary well in advance of closing to avoid inadvertent disqualification of deferral treatment."),
 ("Practitioner Perspective", "Economic Substance Risk Assessment",
  "Transactions structured primarily to generate tax benefits should be evaluated against both the objective economic effect and subjective business purpose prongs, since the codified economic substance doctrine applies strict liability penalties when transactions are recast."),
 ("Practitioner Perspective", "Innocent Spouse Relief Strategy",
  "Spouses seeking relief from joint liability should gather evidence of financial control, knowledge of the underlying transactions, and economic hardship, as the equitable factors under Section 6015(f) are weighed holistically by the Tax Court."),
 ("Practitioner Perspective", "Captive Insurance Structuring",
  "Properly structured captive insurance arrangements require genuine risk shifting and risk distribution across unrelated insureds; arrangements lacking these elements risk full disallowance of premium deductions and exposure to penalties."),
 ("Practitioner Perspective", "Hobby Loss Avoidance",
  "Taxpayers operating activities with a history of losses should maintain business plans, separate books, and evidence of efforts to improve profitability to support a profit motive under the nine-factor test."),
 ("Practitioner Perspective", "Conservation Easement Valuation Diligence",
  "Donors should obtain independent, well-supported appraisals that avoid speculative highest-and-best-use assumptions, given heightened IRS scrutiny and litigation involving syndicated conservation easement transactions."),
]

questions_per_doc = 5

def slugify(s):
    return "".join(c if c.isalnum() else "_" for c in s)[:60]

doc_index = []
doc_id = 1

def write_doc(category, title, subtitle, body, doc_id):
    fname = f"DOC{doc_id:03d}_{category}_{slugify(title)}.txt"
    path = os.path.join(OUT, fname)
    with open(path, "w") as f:
        f.write(f"DOCUMENT ID: DOC{doc_id:03d}\n")
        f.write(f"CATEGORY: {category}\n")
        f.write(f"TITLE: {title}\n")
        f.write(f"SUBTITLE: {subtitle}\n")
        f.write("-"*70 + "\n\n")
        f.write(body + "\n")
    return fname

# Generate ~40 Acts/Code sections (with variation to hit 100 total across 3 categories)
records = []

def expand(category, items, n_each_variants=1):
    return items

all_items = []
for t, s, b in acts:
    all_items.append(("ACT", t, s, f"This provision of the U.S. tax code {b}\n\nApplicability: This section applies to individual and business taxpayers subject to U.S. federal income tax jurisdiction. Compliance failures may result in penalties, interest, or denial of claimed benefits.\n\nKey considerations: taxpayers should consult current IRS guidance, revenue rulings, and Treasury Regulations interpreting this provision before relying on it for tax positions."))
for t, s, b in courts:
    all_items.append(("COURT_JUDGEMENT", t, s, f"Case Summary: {b}\n\nHolding: The court's decision in this matter clarifies the application of relevant Internal Revenue Code provisions and underlying Treasury Regulations to the specific fact pattern presented.\n\nPractical Impact: Practitioners advising similarly situated taxpayers should consider this precedent when evaluating audit risk and structuring compliant transactions."))
for t, s, b in povs:
    all_items.append(("POV", t, s, f"{b}\n\nThis perspective reflects common practitioner guidance based on current case law and IRS administrative practice as of the most recent tax year, and should be confirmed against the latest statutory and regulatory developments."))

# duplicate/vary items with different fact patterns to reach 100 docs total
extra_topics = [
 "Section 199A QBI limitation phase-out for specified service businesses",
 "Net Operating Loss carryforward limitations post-TCJA",
 "Excess business loss limitation under Section 461(l)",
 "Foreign Tax Credit limitation calculations",
 "Section 1202 Qualified Small Business Stock exclusion",
 "Self-employment tax treatment of LLC members",
 "Home office deduction substantiation requirements",
 "Section 280E limitations for cannabis businesses",
 "Installment sale method reporting under Section 453",
 "Section 6700 abusive tax shelter promoter penalties",
 "Offer in Compromise eligibility standards",
 "IRS Collection Due Process hearing rights",
 "Section 7491 burden of production shift in IRS examinations",
 "State residency and domicile tax disputes",
 "Section 6038 foreign corporation reporting penalties",
 "Partnership audit regime under the BBA",
 "Cost segregation studies and bonus depreciation",
 "Section 4940 private foundation excise tax",
 "Qualified Opportunity Zone deferral requirements",
 "Section 6694 return preparer penalties",
 "Worker classification under state ABC tests",
 "IRA early withdrawal penalty exceptions",
 "Section 6038D specified foreign financial asset reporting",
 "S corporation reasonable cause for late election relief",
 "Section 351 tax-free incorporation requirements",
 "Disguised sale rules under partnership taxation",
 "Tax treatment of cancellation of debt income",
 "Section 469 material participation tests",
 "Statute of limitations on refund claims",
 "Section 7206 tax return preparer fraud",
]

for i, topic in enumerate(extra_topics):
    cat = ["ACT", "COURT_JUDGEMENT", "POV"][i % 3]
    if cat == "ACT":
        body = f"This provision addresses {topic.lower()}. It establishes specific requirements that taxpayers and their advisors must satisfy to achieve the intended tax treatment.\n\nApplicability: Applies to taxpayers engaging in the relevant transaction or activity described, subject to thresholds and effective dates specified in the governing statute and regulations.\n\nKey considerations: Taxpayers should maintain contemporaneous documentation and consult current IRS guidance before relying on this provision."
        all_items.append(("ACT", f"Provision Regarding {topic.title()}", "Code Provision Summary", body))
    elif cat == "COURT_JUDGEMENT":
        body = f"Case Summary: This matter involved a dispute concerning {topic.lower()}. The taxpayer's position was challenged by the IRS on examination, leading to litigation before the relevant court.\n\nHolding: The court applied existing statutory and regulatory frameworks to resolve the dispute, providing guidance for similarly situated taxpayers.\n\nPractical Impact: This decision informs compliance and planning approaches for transactions involving {topic.lower()}."
        all_items.append(("COURT_JUDGEMENT", f"Dispute Concerning {topic.title()}", "Litigation Summary", body))
    else:
        body = f"Practitioners advising on {topic.lower()} should proactively review applicable statutory thresholds, maintain robust documentation, and monitor evolving IRS guidance, since this area has been subject to increased scrutiny in recent examination cycles."
        all_items.append(("POV", f"Planning Considerations for {topic.title()}", "Practitioner Perspective", body))

print(f"Total raw items before padding: {len(all_items)}")

# Pad to exactly 100 by adding numbered variant POV/ACT/COURT docs if needed
while len(all_items) < 100:
    idx = len(all_items)
    all_items.append(("POV", f"General Tax Compliance Note {idx}", "Practitioner Perspective",
        f"This note addresses general U.S. federal tax compliance considerations applicable to individual and business taxpayers, emphasizing the importance of accurate recordkeeping, timely filing, and proactive engagement with qualified tax professionals."))

all_items = all_items[:100]
print(f"Final doc count: {len(all_items)}")

manifest = []
for i, (cat, title, sub, body) in enumerate(all_items, start=1):
    fname = write_doc(cat, title, sub, body, i)
    manifest.append({"doc_id": f"DOC{i:03d}", "category": cat, "title": title, "subtitle": sub, "filename": fname})

with open("/home/claude/project/data/manifest.json", "w") as f:
    json.dump(manifest, f, indent=2)

print("Done. Categories:", {c: sum(1 for m in manifest if m["category"]==c) for c in set(m["category"] for m in manifest)})

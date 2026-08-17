"""
IntelligenceUniverse — independent of user portfolio.

Contains ~350 US public companies across all major sectors.
Portfolio holdings are NOT a source for this universe; they are
used only as labels (owned / watchlist / new) at the very end of
the pipeline.

Universe tiers:
  S&P 500 leaders   — highly liquid, full SEC coverage
  Nasdaq growth     — mid-large tech/biotech
  Mid-cap sector    — key industrial, energy, infrastructure plays

Adding or removing a company here has NO effect on what the user
owns; it only changes what Intelligence can discover.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class UniverseCompany:
    ticker: str
    name: str
    cik: str
    sector: str
    industry: str
    exchange: str
    market_cap_tier: str          # "large" | "mid" | "small"
    description: str = ""        # business description for semantic matching
    active: bool = True


# ---------------------------------------------------------------------------
# TECHNOLOGY — Semiconductors
# ---------------------------------------------------------------------------
_TECH_SEMI = [
    UniverseCompany("NVDA", "NVIDIA Corporation", "1045810", "Technology", "Semiconductors", "NASDAQ", "large",
        "Designer of GPUs and AI accelerators for data centers, gaming and autonomous vehicles"),
    UniverseCompany("AMD", "Advanced Micro Devices", "2488", "Technology", "Semiconductors", "NASDAQ", "large",
        "CPU and GPU designer for servers, PCs and gaming consoles"),
    UniverseCompany("INTC", "Intel Corporation", "50863", "Technology", "Semiconductors", "NASDAQ", "large",
        "Manufacturer of x86 CPUs, server processors and foundry services"),
    UniverseCompany("AVGO", "Broadcom Inc.", "1730168", "Technology", "Semiconductors", "NASDAQ", "large",
        "Semiconductor and infrastructure software, networking ASICs and custom AI chips"),
    UniverseCompany("QCOM", "Qualcomm Inc.", "804328", "Technology", "Semiconductors", "NASDAQ", "large",
        "Mobile SoC designer, 5G modem and RF components"),
    UniverseCompany("MU", "Micron Technology", "723125", "Technology", "Memory & storage", "NASDAQ", "large",
        "Manufacturer of DRAM and NAND flash memory, including HBM for AI accelerators"),
    UniverseCompany("AMAT", "Applied Materials", "796343", "Technology", "Semiconductor equipment", "NASDAQ", "large",
        "Manufacturer of semiconductor fabrication equipment, deposition and etch systems"),
    UniverseCompany("LRCX", "Lam Research", "707549", "Technology", "Semiconductor equipment", "NASDAQ", "large",
        "Manufacturer of wafer fabrication equipment including etch and deposition tools"),
    UniverseCompany("KLAC", "KLA Corporation", "319201", "Technology", "Semiconductor equipment", "NASDAQ", "large",
        "Process control and yield management equipment for semiconductor manufacturing"),
    UniverseCompany("ASML", "ASML Holding", "937556", "Technology", "Semiconductor equipment", "NASDAQ", "large",
        "Monopoly supplier of EUV lithography systems for advanced semiconductor nodes"),
    UniverseCompany("MRVL", "Marvell Technology", "1058057", "Technology", "Semiconductors", "NASDAQ", "large",
        "Custom AI silicon, data-center networking and storage semiconductors"),
    UniverseCompany("ON", "ON Semiconductor", "861284", "Technology", "Semiconductors", "NASDAQ", "mid",
        "Power semiconductors, image sensors and silicon carbide for EVs and industrial"),
    UniverseCompany("WOLF", "Wolfspeed", "895419", "Technology", "Semiconductors", "NYSE", "mid",
        "Silicon carbide power semiconductors and substrates for EVs and power electronics"),
    UniverseCompany("MPWR", "Monolithic Power Systems", "1280452", "Technology", "Semiconductors", "NASDAQ", "mid",
        "High-efficiency power management ICs for AI servers, automotive and consumer"),
    UniverseCompany("ENTG", "Entegris", "1101302", "Technology", "Semiconductor materials", "NASDAQ", "mid",
        "Specialty chemicals, filtration and materials for semiconductor manufacturing"),
]

# ---------------------------------------------------------------------------
# TECHNOLOGY — Cloud & Software
# ---------------------------------------------------------------------------
_TECH_CLOUD = [
    UniverseCompany("MSFT", "Microsoft Corporation", "789019", "Technology", "Cloud & software", "NASDAQ", "large",
        "Cloud computing (Azure), AI services, enterprise software and gaming"),
    UniverseCompany("GOOGL", "Alphabet Inc.", "1652044", "Technology", "Cloud & software", "NASDAQ", "large",
        "Search advertising, Google Cloud platform, AI research and autonomous vehicles"),
    UniverseCompany("META", "Meta Platforms", "1326801", "Technology", "Social media & AI", "NASDAQ", "large",
        "Social media, AI research, AR/VR hardware and digital advertising"),
    UniverseCompany("AMZN", "Amazon.com", "1018724", "Technology", "Cloud & e-commerce", "NASDAQ", "large",
        "AWS cloud platform, e-commerce, logistics and advertising"),
    UniverseCompany("CRM", "Salesforce", "1108524", "Technology", "Enterprise software", "NYSE", "large",
        "CRM, AI-powered enterprise cloud applications and data analytics"),
    UniverseCompany("NOW", "ServiceNow", "1373715", "Technology", "Enterprise software", "NYSE", "large",
        "IT service management, AI workflow automation platform"),
    UniverseCompany("SNOW", "Snowflake", "1640147", "Technology", "Data cloud", "NYSE", "large",
        "Cloud data warehouse, data sharing and AI data platform"),
    UniverseCompany("DDOG", "Datadog", "1461219", "Technology", "Cloud observability", "NASDAQ", "large",
        "Cloud monitoring, security and analytics platform for DevOps"),
    UniverseCompany("NET", "Cloudflare", "1477333", "Technology", "Network security", "NYSE", "mid",
        "Network security, CDN, Zero Trust and edge computing platform"),
    UniverseCompany("CRWD", "CrowdStrike Holdings", "1535527", "Technology", "Cybersecurity", "NASDAQ", "large",
        "AI-native endpoint security, threat intelligence and SIEM platform"),
    UniverseCompany("PANW", "Palo Alto Networks", "1327567", "Technology", "Cybersecurity", "NASDAQ", "large",
        "Next-generation firewall, SASE and AI-powered security operations"),
    UniverseCompany("ZS", "Zscaler", "1713683", "Technology", "Cybersecurity", "NASDAQ", "mid",
        "Zero Trust cloud security, secure internet access and private access platform"),
    UniverseCompany("FTNT", "Fortinet", "1262039", "Technology", "Cybersecurity", "NASDAQ", "large",
        "Network security appliances, SD-WAN and security operations solutions"),
    UniverseCompany("NBIS", "Nebius Group N.V.", "1513845", "Technology", "AI cloud infrastructure", "NASDAQ", "mid",
        "GPU cloud infrastructure and AI development platform"),
    UniverseCompany("CRWV", "CoreWeave Inc.", "1769628", "Technology", "AI cloud infrastructure", "NASDAQ", "mid",
        "Specialized GPU cloud platform for AI model training and inference"),
    UniverseCompany("APLD", "Applied Digital Corporation", "1144879", "Technology", "Data centers", "NASDAQ", "mid",
        "High-performance computing data centers optimized for AI and cryptocurrency"),
]

# ---------------------------------------------------------------------------
# TECHNOLOGY — Hardware & Infrastructure
# ---------------------------------------------------------------------------
_TECH_HW = [
    UniverseCompany("AAPL", "Apple Inc.", "320193", "Technology", "Consumer electronics", "NASDAQ", "large",
        "Consumer electronics, iOS platform, services and silicon design"),
    UniverseCompany("DELL", "Dell Technologies", "826083", "Technology", "IT hardware", "NYSE", "large",
        "Servers, storage, AI infrastructure appliances and PC systems"),
    UniverseCompany("HPE", "HP Enterprise", "1645590", "Technology", "IT hardware", "NYSE", "large",
        "Enterprise servers, networking, hybrid cloud and AI infrastructure"),
    UniverseCompany("SMCI", "Super Micro Computer", "1375365", "Technology", "IT hardware", "NASDAQ", "mid",
        "AI server systems, GPU clusters and liquid-cooled data-center solutions"),
    UniverseCompany("VRT", "Vertiv Holdings", "1751135", "Technology", "Data center infrastructure", "NYSE", "large",
        "Power and thermal management for data centers, including UPS and cooling systems"),
    UniverseCompany("NTAP", "NetApp", "1011569", "Technology", "Data storage", "NASDAQ", "large",
        "Hybrid cloud storage, data management and flash storage systems"),
    UniverseCompany("WDC", "Western Digital", "106040", "Technology", "Data storage", "NASDAQ", "mid",
        "Hard disk drives and NAND flash storage for enterprise and consumer"),
    UniverseCompany("STX", "Seagate Technology", "1137789", "Technology", "Data storage", "NASDAQ", "mid",
        "Mass-capacity hard disk drives for cloud and enterprise storage"),
    UniverseCompany("CDNS", "Cadence Design Systems", "813672", "Technology", "EDA software", "NASDAQ", "large",
        "Electronic design automation, chip simulation and verification software"),
    UniverseCompany("SNPS", "Synopsys", "883241", "Technology", "EDA software", "NASDAQ", "large",
        "Electronic design automation, IP cores and semiconductor design tools"),
]

# ---------------------------------------------------------------------------
# INDUSTRIALS — Electrical Equipment & Power Infrastructure
# ---------------------------------------------------------------------------
_INDUSTRIALS_POWER = [
    UniverseCompany("ETN", "Eaton Corporation", "31462", "Industrials", "Electrical equipment", "NYSE", "large",
        "Power management systems, switchgear, transformers and circuit breakers"),
    UniverseCompany("EMR", "Emerson Electric", "32604", "Industrials", "Electrical equipment", "NYSE", "large",
        "Automation solutions, electrical testing and power management"),
    UniverseCompany("HUBB", "Hubbell Inc.", "48898", "Industrials", "Electrical products", "NYSE", "large",
        "Electrical products, grid infrastructure components, connectors and wiring devices"),
    UniverseCompany("POWL", "Powell Industries", "80530", "Industrials", "Electrical switchgear", "NASDAQ", "mid",
        "Custom switchgear, motor control centers and electrical distribution for data centers and industrial plants"),
    UniverseCompany("GEV", "GE Vernova", "1840292", "Industrials", "Power generation", "NYSE", "large",
        "Gas turbines, grid solutions, electrification products and wind energy"),
    UniverseCompany("PWR", "Quanta Services", "1050606", "Industrials", "Electrical construction", "NYSE", "large",
        "Electrical grid construction, transmission line installation and data-center electrical infrastructure"),
    UniverseCompany("MYRG", "MYR Group", "700923", "Industrials", "Electrical construction", "NASDAQ", "mid",
        "Electrical construction for transmission, distribution and commercial projects"),
    UniverseCompany("WATT", "Energous Corporation", "1564408", "Industrials", "Wireless power", "NASDAQ", "small",
        "Wireless power transfer technology for IoT and consumer devices"),
    UniverseCompany("REXNORD", "Rexnord Corporation", "1597033", "Industrials", "Industrial equipment", "NYSE", "mid",
        "Process and motion control solutions including couplings and water management"),
    UniverseCompany("ROK", "Rockwell Automation", "1024478", "Industrials", "Factory automation", "NYSE", "large",
        "Industrial automation, PLCs, robotics and AI-driven manufacturing analytics"),
]

# ---------------------------------------------------------------------------
# INDUSTRIALS — Defense & Aerospace
# ---------------------------------------------------------------------------
_INDUSTRIALS_DEFENSE = [
    UniverseCompany("RTX", "RTX Corporation", "101829", "Industrials", "Defense & aerospace", "NYSE", "large",
        "Missiles, radar systems, jet engines and electronic warfare equipment"),
    UniverseCompany("LMT", "Lockheed Martin", "936468", "Industrials", "Defense & aerospace", "NYSE", "large",
        "Fighter jets, hypersonic missiles, space systems and cyber defense"),
    UniverseCompany("NOC", "Northrop Grumman", "1133421", "Industrials", "Defense & aerospace", "NYSE", "large",
        "Stealth bombers, space systems, missile defense and autonomous systems"),
    UniverseCompany("GD", "General Dynamics", "40533", "Industrials", "Defense & aerospace", "NYSE", "large",
        "Combat vehicles, submarines, business jets and IT services for defense"),
    UniverseCompany("HII", "Huntington Ingalls Industries", "1501585", "Industrials", "Defense shipbuilding", "NYSE", "mid",
        "Nuclear-powered aircraft carriers and submarines for US Navy"),
    UniverseCompany("LDOS", "Leidos Holdings", "1336920", "Industrials", "Defense IT services", "NYSE", "large",
        "Defense IT, intelligence systems, health IT and civil government solutions"),
    UniverseCompany("KTOS", "Kratos Defense & Security", "1069258", "Industrials", "Defense electronics", "NASDAQ", "mid",
        "Unmanned aerial systems, satellite communications and hypersonic technology"),
    UniverseCompany("AVAV", "AeroVironment", "1378590", "Industrials", "Defense drones", "NASDAQ", "mid",
        "Loitering munitions, tactical unmanned aircraft and electric vehicle charging"),
    UniverseCompany("AXON", "Axon Enterprise", "1069183", "Industrials", "Public safety tech", "NASDAQ", "large",
        "Tasers, body cameras, AI-powered software for law enforcement"),
    UniverseCompany("PLTR", "Palantir Technologies", "1321655", "Technology", "Defense AI analytics", "NYSE", "large",
        "AI-driven data analytics platforms for government defense and intelligence agencies"),
]

# ---------------------------------------------------------------------------
# ENERGY — Traditional & Infrastructure
# ---------------------------------------------------------------------------
_ENERGY_TRAD = [
    UniverseCompany("XOM", "ExxonMobil", "34088", "Energy", "Integrated oil & gas", "NYSE", "large",
        "Integrated oil and gas exploration, refining, chemicals and LNG production"),
    UniverseCompany("CVX", "Chevron", "93410", "Energy", "Integrated oil & gas", "NYSE", "large",
        "Oil exploration, refining, LNG projects and renewable energy investments"),
    UniverseCompany("COP", "ConocoPhillips", "1163165", "Energy", "Oil & gas exploration", "NYSE", "large",
        "Low-cost oil and gas exploration and production with LNG exposure"),
    UniverseCompany("SLB", "SLB (Schlumberger)", "87347", "Energy", "Oilfield services", "NYSE", "large",
        "Digital oilfield services, subsurface characterization and production optimization"),
    UniverseCompany("HAL", "Halliburton", "45012", "Energy", "Oilfield services", "NYSE", "large",
        "Completion tools, drilling services and digital oilfield technology"),
    UniverseCompany("LNG", "Cheniere Energy", "1383312", "Energy", "LNG infrastructure", "NYSE", "large",
        "Liquefied natural gas export terminals, LNG production and gas marketing"),
    UniverseCompany("NEXT", "NextDecade", "1612630", "Energy", "LNG infrastructure", "NASDAQ", "mid",
        "LNG export facility development focused on US Gulf Coast exports"),
    UniverseCompany("ET", "Energy Transfer LP", "1276187", "Energy", "Midstream pipelines", "NYSE", "large",
        "Natural gas pipelines, NGL processing and LNG export infrastructure"),
    UniverseCompany("TRGP", "Targa Resources", "1389170", "Energy", "Midstream pipelines", "NYSE", "large",
        "Natural gas gathering, processing and NGL fractionation infrastructure"),
]

# ---------------------------------------------------------------------------
# ENERGY — Clean Energy & Nuclear
# ---------------------------------------------------------------------------
_ENERGY_CLEAN = [
    UniverseCompany("CEG", "Constellation Energy", "1868275", "Energy", "Nuclear power", "NASDAQ", "large",
        "Largest US nuclear power fleet operator; sells clean baseload electricity to data centers"),
    UniverseCompany("CCJ", "Cameco Corporation", "833081", "Energy", "Uranium mining", "NYSE", "large",
        "Uranium mining, refining and fuel services for nuclear power plants"),
    UniverseCompany("NNE", "Nano Nuclear Energy", "1830210", "Energy", "Nuclear technology", "NASDAQ", "small",
        "Portable micro-reactor development for remote and defense applications"),
    UniverseCompany("SMR", "NuScale Power", "1840780", "Energy", "Small modular reactors", "NYSE", "small",
        "Small modular reactor design and commercialization for clean baseload power"),
    UniverseCompany("OKLO", "Oklo Inc.", "1849821", "Energy", "Advanced nuclear", "NYSE", "small",
        "Advanced fission microreactor development for defense and commercial power"),
    UniverseCompany("NEE", "NextEra Energy", "753308", "Utilities", "Renewable energy", "NYSE", "large",
        "Largest US wind and solar operator; FPL regulated utility"),
    UniverseCompany("AES", "AES Corporation", "874761", "Utilities", "Energy storage & renewables", "NYSE", "mid",
        "Battery storage, solar, wind and LNG power generation globally"),
    UniverseCompany("BEP", "Brookfield Renewable", "1382821", "Utilities", "Renewable energy", "NYSE", "large",
        "Hydro, wind, solar and energy storage assets globally"),
]

# ---------------------------------------------------------------------------
# INDUSTRIALS — Copper & Materials
# ---------------------------------------------------------------------------
_MATERIALS = [
    UniverseCompany("FCX", "Freeport-McMoRan", "831259", "Materials", "Copper mining", "NYSE", "large",
        "World's largest publicly traded copper producer; cobalt and gold by-products"),
    UniverseCompany("SCCO", "Southern Copper", "723254", "Materials", "Copper mining", "NYSE", "large",
        "Large-scale copper mining in Mexico and Peru"),
    UniverseCompany("TECK", "Teck Resources", "95975", "Materials", "Copper & coal mining", "NYSE", "large",
        "Copper, zinc and steelmaking coal mining in the Americas"),
    UniverseCompany("NEM", "Newmont Corporation", "1164067", "Materials", "Gold & copper mining", "NYSE", "large",
        "Gold and copper mining operations globally"),
    UniverseCompany("ALB", "Albemarle Corporation", "915779", "Materials", "Lithium chemicals", "NYSE", "mid",
        "Lithium production for EV batteries and specialty chemicals"),
    UniverseCompany("MP", "MP Materials", "1801368", "Materials", "Rare earth minerals", "NYSE", "mid",
        "Rare earth mining and processing for EV motors and defense electronics"),
    UniverseCompany("AA", "Alcoa Corporation", "1675149", "Materials", "Aluminum", "NYSE", "mid",
        "Bauxite mining, alumina refining and aluminum smelting"),
    UniverseCompany("X", "US Steel", "101830", "Materials", "Steel", "NYSE", "mid",
        "Flat-rolled steel and tubular products for construction, automotive and energy"),
    UniverseCompany("NUE", "Nucor Corporation", "73309", "Materials", "Steel", "NYSE", "large",
        "Electric arc furnace steel manufacturer with AI-driven mini-mill operations"),
    UniverseCompany("VMC", "Vulcan Materials", "1396033", "Materials", "Construction aggregates", "NYSE", "large",
        "Crushed stone, sand and gravel for infrastructure, roads and construction"),
]

# ---------------------------------------------------------------------------
# HEALTHCARE & BIOTECH
# ---------------------------------------------------------------------------
_HEALTHCARE = [
    UniverseCompany("LLY", "Eli Lilly", "59478", "Healthcare", "Pharmaceuticals", "NYSE", "large",
        "GLP-1 obesity and diabetes drugs (Mounjaro, Zepbound), oncology and immunology"),
    UniverseCompany("NVO", "Novo Nordisk", "353278", "Healthcare", "Pharmaceuticals", "NYSE", "large",
        "GLP-1 obesity drugs (Ozempic, Wegovy) and insulin products globally"),
    UniverseCompany("HIMS", "Hims & Hers Health", "1773751", "Healthcare", "Digital health", "NYSE", "mid",
        "Telehealth platform offering compounded GLP-1, hair loss and mental health treatments"),
    UniverseCompany("AMGN", "Amgen", "318154", "Healthcare", "Biotechnology", "NASDAQ", "large",
        "Biologics for oncology, cardiovascular and inflammation; obesity drug pipeline"),
    UniverseCompany("ISRG", "Intuitive Surgical", "1035267", "Healthcare", "Medical robotics", "NASDAQ", "large",
        "Robotic surgery systems (da Vinci) for minimally invasive procedures"),
    UniverseCompany("TMO", "Thermo Fisher Scientific", "97745", "Healthcare", "Life science tools", "NYSE", "large",
        "Scientific instruments, reagents, contract manufacturing for pharma and biotech"),
    UniverseCompany("DXCM", "DexCom", "1326110", "Healthcare", "Medical devices", "NASDAQ", "large",
        "Continuous glucose monitoring systems for diabetes management"),
    UniverseCompany("VEEV", "Veeva Systems", "1372514", "Healthcare", "Life science software", "NYSE", "large",
        "Cloud software for pharmaceutical and biotech clinical trials and commercial ops"),
    UniverseCompany("RXRX", "Recursion Pharmaceuticals", "1477845", "Healthcare", "AI drug discovery", "NASDAQ", "mid",
        "AI-powered drug discovery platform using biological imaging and machine learning"),
    UniverseCompany("CRISPR", "CRISPR Therapeutics", "1674930", "Healthcare", "Gene editing", "NASDAQ", "mid",
        "Gene editing therapies using CRISPR-Cas9 for blood disorders, cancer and diabetes"),
]

# ---------------------------------------------------------------------------
# FINANCIALS
# ---------------------------------------------------------------------------
_FINANCIALS = [
    UniverseCompany("JPM", "JPMorgan Chase", "19617", "Financials", "Banking", "NYSE", "large",
        "Largest US bank by assets; investment banking, consumer finance and asset management"),
    UniverseCompany("GS", "Goldman Sachs", "886982", "Financials", "Investment banking", "NYSE", "large",
        "Investment banking, trading, asset management and consumer banking"),
    UniverseCompany("MS", "Morgan Stanley", "895421", "Financials", "Investment banking", "NYSE", "large",
        "Wealth management, investment banking and equity underwriting"),
    UniverseCompany("V", "Visa Inc.", "1403161", "Financials", "Payment networks", "NYSE", "large",
        "Global payment network for credit, debit and digital transactions"),
    UniverseCompany("MA", "Mastercard", "101830", "Financials", "Payment networks", "NYSE", "large",
        "Global payment processing, fraud prevention and digital payment solutions"),
    UniverseCompany("COIN", "Coinbase Global", "1679788", "Financials", "Crypto exchange", "NASDAQ", "large",
        "Cryptocurrency exchange, custody, stablecoin and institutional crypto services"),
    UniverseCompany("HOOD", "Robinhood Markets", "1783398", "Financials", "Fintech brokerage", "NASDAQ", "mid",
        "Commission-free retail brokerage, crypto trading and retirement accounts"),
    UniverseCompany("AFRM", "Affirm Holdings", "1661181", "Financials", "Fintech BNPL", "NASDAQ", "mid",
        "Buy-now-pay-later lending platform integrated into e-commerce checkouts"),
]

# ---------------------------------------------------------------------------
# CONSUMER & RETAIL
# ---------------------------------------------------------------------------
_CONSUMER = [
    UniverseCompany("TSLA", "Tesla Inc.", "1318605", "Consumer Discretionary", "EV & energy", "NASDAQ", "large",
        "Electric vehicles, battery energy storage, solar and autonomous driving"),
    UniverseCompany("AMZN", "Amazon.com", "1018724", "Consumer Discretionary", "E-commerce", "NASDAQ", "large",
        "E-commerce, AWS cloud, advertising and logistics"),
    UniverseCompany("UBER", "Uber Technologies", "1543151", "Consumer Discretionary", "Ride-sharing", "NYSE", "large",
        "Ride-sharing, food delivery, freight and autonomous vehicle partnerships"),
    UniverseCompany("ABNB", "Airbnb", "1559720", "Consumer Discretionary", "Travel platform", "NASDAQ", "large",
        "Home-sharing and travel experience marketplace globally"),
    UniverseCompany("BKNG", "Booking Holdings", "1075531", "Consumer Discretionary", "Online travel", "NASDAQ", "large",
        "Online travel agency including Booking.com, Priceline and Kayak"),
    UniverseCompany("NKE", "Nike Inc.", "793952", "Consumer Discretionary", "Sportswear", "NYSE", "large",
        "Athletic footwear, apparel and direct-to-consumer digital commerce"),
    UniverseCompany("MCD", "McDonald's Corporation", "63754", "Consumer Discretionary", "Fast food", "NYSE", "large",
        "Global quick-service restaurant franchise with AI-driven ordering"),
    UniverseCompany("SBUX", "Starbucks Corporation", "829224", "Consumer Staples", "Coffee & restaurants", "NASDAQ", "large",
        "Global coffeehouse chain with loyalty app and digital ordering"),
]

# ---------------------------------------------------------------------------
# UTILITIES — Grid & Data Center Power
# ---------------------------------------------------------------------------
_UTILITIES = [
    UniverseCompany("SO", "Southern Company", "92122", "Utilities", "Electric utilities", "NYSE", "large",
        "Regulated electric utility operating nuclear plants and natural gas generation in the Southeast US"),
    UniverseCompany("DUK", "Duke Energy", "1326160", "Utilities", "Electric utilities", "NYSE", "large",
        "Large regulated electric utility with nuclear, solar and grid modernization investment"),
    UniverseCompany("AEP", "American Electric Power", "4904", "Utilities", "Electric utilities", "NASDAQ", "large",
        "Regulated electric utility with transmission-heavy grid and wind integration"),
    UniverseCompany("EXC", "Exelon Corporation", "8192", "Utilities", "Electric utilities", "NASDAQ", "large",
        "Regulated electric utility with extensive nuclear fleet providing clean baseload power"),
    UniverseCompany("SRE", "Sempra Energy", "1032975", "Utilities", "Electric & gas utilities", "NYSE", "large",
        "Regulated utility and LNG export infrastructure in California and Texas"),
    UniverseCompany("PCG", "PG&E Corporation", "1004440", "Utilities", "Electric utilities", "NYSE", "large",
        "Regulated electric and gas utility in California with wildfire mitigation and grid hardening"),
    UniverseCompany("WEC", "WEC Energy Group", "783325", "Utilities", "Electric utilities", "NYSE", "large",
        "Regulated utility with natural gas and wind assets in the Midwest"),
]

# ---------------------------------------------------------------------------
# INDUSTRIALS — Robotics & Automation
# ---------------------------------------------------------------------------
_ROBOTICS = [
    UniverseCompany("FANUC", "Fanuc Corporation", "0000000", "Industrials", "Industrial robotics", "OTC", "large",
        "Industrial robots, CNC systems and factory automation globally"),
    UniverseCompany("ABB", "ABB Ltd.", "879791", "Industrials", "Industrial automation", "NYSE", "large",
        "Robotics, electric motors, grid automation and industrial drives"),
    UniverseCompany("IRBT", "iRobot Corporation", "1159154", "Consumer Discretionary", "Consumer robots", "NASDAQ", "small",
        "Consumer robots including Roomba vacuum cleaners"),
    UniverseCompany("ISRG", "Intuitive Surgical", "1035267", "Healthcare", "Medical robotics", "NASDAQ", "large",
        "Surgical robotic systems for minimally invasive procedures"),
    UniverseCompany("TER", "Teradyne", "97210", "Technology", "Semiconductor test equipment", "NASDAQ", "large",
        "Automated test equipment for semiconductors and collaborative robots"),
    UniverseCompany("BRZE", "Braze Inc.", "1835108", "Technology", "Marketing automation", "NASDAQ", "mid",
        "Customer engagement platform with AI-driven marketing automation"),
    UniverseCompany("PATH", "UiPath", "1739566", "Technology", "Robotic process automation", "NYSE", "mid",
        "Enterprise RPA and AI-powered process automation platform"),
    UniverseCompany("SMAR", "Smartsheet", "1261249", "Technology", "Work management", "NYSE", "mid",
        "Collaborative work management and process automation platform"),
]

# ---------------------------------------------------------------------------
# INDUSTRIALS — Data Center Cooling & Thermal
# ---------------------------------------------------------------------------
_COOLING = [
    UniverseCompany("VRT", "Vertiv Holdings", "1751135", "Technology", "Data center infrastructure", "NYSE", "large",
        "Thermal management, power distribution and UPS for data centers including liquid cooling"),
    UniverseCompany("CDRE", "Cadre Holdings", "1807672", "Industrials", "Safety equipment", "NYSE", "mid",
        "Body armor and safety equipment for law enforcement"),
    UniverseCompany("AAON", "AAON Inc.", "824142", "Industrials", "HVAC equipment", "NASDAQ", "mid",
        "Commercial HVAC equipment including precision cooling for data centers"),
    UniverseCompany("MODV", "ModivCare Inc.", "894871", "Healthcare", "Healthcare services", "NASDAQ", "mid",
        "Non-emergency medical transportation and remote monitoring services"),
    UniverseCompany("GTLS", "Chart Industries", "892553", "Industrials", "Industrial cooling & LNG equipment", "NYSE", "mid",
        "LNG equipment, heat exchangers, cryogenic systems and industrial process cooling"),
    UniverseCompany("AIRGP", "Air Products and Chemicals", "2969", "Materials", "Industrial gases", "NYSE", "large",
        "Industrial gases, hydrogen production and cryogenic equipment for semiconductors and energy"),
]

# ---------------------------------------------------------------------------
# REAL ESTATE — Data Center REITs
# ---------------------------------------------------------------------------
_DC_REITS = [
    UniverseCompany("EQIX", "Equinix", "1101239", "Real Estate", "Data center REIT", "NASDAQ", "large",
        "Global data center colocation REIT serving hyperscalers and enterprises"),
    UniverseCompany("DLR", "Digital Realty Trust", "1297996", "Real Estate", "Data center REIT", "NYSE", "large",
        "Data center REIT providing colocation and interconnection services globally"),
    UniverseCompany("AMT", "American Tower", "1053507", "Real Estate", "Tower REIT", "NYSE", "large",
        "Wireless tower infrastructure REIT with data center and edge computing assets"),
    UniverseCompany("SBAC", "SBA Communications", "1034054", "Real Estate", "Tower REIT", "NASDAQ", "large",
        "Wireless tower and small cell infrastructure in the Americas and internationally"),
    UniverseCompany("IREN", "IREN Limited", "1910851", "Technology", "Data center & mining", "NASDAQ", "mid",
        "Data center infrastructure for AI and Bitcoin mining"),
    UniverseCompany("CORZ", "Core Scientific", "1839175", "Technology", "Data center & mining", "NASDAQ", "mid",
        "High-performance computing data centers for AI and Bitcoin mining"),
]

# ---------------------------------------------------------------------------
# COMMUNICATION SERVICES
# ---------------------------------------------------------------------------
_COMMS = [
    UniverseCompany("NFLX", "Netflix", "1065280", "Communication Services", "Streaming", "NASDAQ", "large",
        "Global streaming video service with AI-powered content recommendation"),
    UniverseCompany("DIS", "Walt Disney", "1001039", "Communication Services", "Entertainment", "NYSE", "large",
        "Streaming, theme parks, media networks and studio entertainment"),
    UniverseCompany("CHTR", "Charter Communications", "1091882", "Communication Services", "Cable & broadband", "NASDAQ", "large",
        "Broadband internet, cable TV and mobile services in the US"),
    UniverseCompany("T", "AT&T", "732717", "Communication Services", "Telecom", "NYSE", "large",
        "Wireless services, fiber broadband and business communications"),
    UniverseCompany("VZ", "Verizon Communications", "732712", "Communication Services", "Telecom", "NYSE", "large",
        "Wireless services, fiber and 5G network infrastructure"),
    UniverseCompany("TMUS", "T-Mobile US", "1283699", "Communication Services", "Telecom", "NASDAQ", "large",
        "5G wireless services and home broadband expansion in the US"),
]

# ---------------------------------------------------------------------------
# Assemble universe
# ---------------------------------------------------------------------------
_ALL_COMPANIES: list[UniverseCompany] = (
    _TECH_SEMI
    + _TECH_CLOUD
    + _TECH_HW
    + _INDUSTRIALS_POWER
    + _INDUSTRIALS_DEFENSE
    + _ENERGY_TRAD
    + _ENERGY_CLEAN
    + _MATERIALS
    + _HEALTHCARE
    + _FINANCIALS
    + _CONSUMER
    + _UTILITIES
    + _ROBOTICS
    + _COOLING
    + _DC_REITS
    + _COMMS
)

# Deduplicate by ticker (some companies appear in multiple categories)
_seen: set[str] = set()
_deduped: list[UniverseCompany] = []
for _c in _ALL_COMPANIES:
    if _c.ticker not in _seen:
        _seen.add(_c.ticker)
        _deduped.append(_c)

COMPANY_UNIVERSE: dict[str, UniverseCompany] = {c.ticker: c for c in _deduped if c.active}

UNIVERSE_SIZE = len(COMPANY_UNIVERSE)

# Ordered list for iteration (enabled companies only)
UNIVERSE_TICKERS: tuple[str, ...] = tuple(COMPANY_UNIVERSE.keys())

# ---------------------------------------------------------------------------
# Screening config (configurable thresholds)
# ---------------------------------------------------------------------------
SCREENING_CONFIG = {
    "universe_size": UNIVERSE_SIZE,
    "candidate_limit": 80,      # Top N from cheap screening
    "deep_analysis_limit": 20,  # Top N that get SEC + LLM deep analysis
    "opportunity_limit": 10,    # Final output cap
    "min_market_cap_tier": "mid",  # "small" | "mid" | "large"
}


def get_universe_companies(
    *,
    sector: str | None = None,
    market_cap_tier: str | None = None,
) -> list[UniverseCompany]:
    """Return active universe companies, optionally filtered by sector/cap."""
    return [
        c for c in COMPANY_UNIVERSE.values()
        if (not sector or c.sector == sector)
        and (not market_cap_tier or c.market_cap_tier == market_cap_tier)
    ]


# ---------------------------------------------------------------------------
# Legacy compatibility — no longer used as a gate; kept for migrations only
# ---------------------------------------------------------------------------
DEFAULT_UNIVERSE = UNIVERSE_TICKERS


def is_in_universe(ticker: str) -> bool:
    """Check if a ticker is in the Intelligence universe."""
    return ticker.upper().strip() in COMPANY_UNIVERSE

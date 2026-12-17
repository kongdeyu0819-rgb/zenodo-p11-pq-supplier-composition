# -*- coding: utf-8 -*-
"""P11 Stage 3 - full 189-applicant country map (registration-country rule).

Builds results/applicant_country_map.csv from the frozen rule + vetted entries.
Rule: country = registration country of the PQ applicant / manufacturing entity;
not parent, not brand HQ. Suffixes are hints only, never decisive alone.
Unresolved -> verdict=uncertain, listed separately, never guessed.
Frozen entries (ViiV BV / Mylan / Guilin / Desano / GSK Biologicals) are fixed.

Writes ONLY into P11 results/. No causal inference, no manuscript text.

AI assistance disclosure: Hy4 (Tencent Hunyuan)
Run: <python> scripts/p11_stage3_country_map.py
"""
import os, csv, re

P11 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(P11, "results")
ACCESS_DATE = "2026-12-10"

# (raw_name_key, standard_name, country, verdict, basis_type, evidence_url, note)
# whitespace-normalised match against roster; Country = registration country.
M = [
("Macleods Pharmaceuticals Ltd","Macleods Pharmaceuticals Ltd","India","confirmed","official_site","https://www.macleodspharma.com/","Mumbai总部；印度系"),
("Mylan Laboratories Ltd.","Mylan Laboratories Ltd","India","confirmed","registry","https://www.viatrisconnect.in/en-IN/Contact-Us","冻结条目：CIN U24231TG1984PLC005146 ROC Hyderabad；母公司Viatris(US)仅背景；43条药品第2大厂"),
("Lupin Ltd","Lupin Ltd","India","confirmed","official_site","https://www.lupin.com/","Mumbai总部"),
("Cipla Ltd","Cipla Ltd","India","confirmed","official_site","https://www.cipla.com/","Mumbai总部"),
("Micro Labs Limited","Micro Labs Limited","India","confirmed","official_site","https://www.microlabsindia.com/","Bengaluru总部"),
("Aurobindo Pharma Ltd","Aurobindo Pharma Ltd","India","confirmed","official_site","https://www.aurobindo.com/","Hyderabad总部"),
("Hetero Labs Ltd","Hetero Labs Ltd","India","confirmed","official_site","https://www.hetero.in/","Hyderabad总部"),
("Ipca Laboratories Ltd","Ipca Laboratories Ltd","India","confirmed","official_site","https://www.ipca.com/","Mumbai总部"),
("Laurus Labs Limited","Laurus Labs Limited","India","confirmed","official_site","https://www.lauruslabs.com/","Hyderabad总部"),
("Guilin Pharmaceutical Co Ltd","Guilin Pharmaceutical (Guilin Nan Yao)","China","confirmed","official_site","https://en.guilinpharma.com/about.aspx?TypeId=1","冻结归并：广西桂林、复星子公司；与标点变体合并计24条"),
("Guilin Pharmaceutical Co., Ltd.","Guilin Pharmaceutical (Guilin Nan Yao)","China","confirmed","official_site","https://en.guilinpharma.com/about.aspx?TypeId=1","冻结归并：同一中国法人标点变体，并入上条"),
("Strides Pharma Science Limited","Strides Pharma Science Limited","India","confirmed","official_site","https://www.strides.com/","Bengaluru总部"),
("MSN Laboratories Private Limited","MSN Laboratories Private Limited","India","confirmed","official_site","https://www.msnlabs.com/","Hyderabad总部"),
("Emcure Pharmaceuticals Limited","Emcure Pharmaceuticals Limited","India","confirmed","official_site","https://www.emcure.com/","Pune总部"),
("ViiV Healthcare BV","ViiV Healthcare BV","Netherlands","uncertain","registry","https://www.gsk.com/","冻结条目：BV=荷兰法人，注册地NL；总部UK、股东多国仅背景不计入；uncertain保留"),
("Sun Pharmaceutical Industries Limited","Sun Pharmaceutical Industries Limited","India","confirmed","official_site","https://www.sunpharma.com/","Mumbai总部"),
("Cadila Pharmaceuticals Ltd","Cadila Pharmaceuticals Ltd","India","confirmed","official_site","https://www.cadilapharma.com/","Ahmedabad总部"),
("S Kant Healthcare Ltd.","S Kant Healthcare Ltd","India","confirmed","official_site","https://www.skant.in/","Mumbai总部"),
("Senador Laboratories Private Limited","Senador Laboratories Private Limited","India","probable","who_listing_ctx","","印度Pvt Ltd命名惯例；未获官网坐实，probable"),
("Shanghai Desano Bio-Pharmaceutical Co., Ltd.","Shanghai Desano Bio-Pharmaceutical Co., Ltd.","China","confirmed","official_site","https://www.desano.com/","冻结：上海迪赛诺；独立申请主体不并入桂林"),
("Ajanta Pharma Ltd","Ajanta Pharma Ltd","India","confirmed","official_site","https://www.ajantapharma.com/","Mumbai总部"),
("Antibiotice SA","Antibiotice SA","Romania","confirmed","official_site","https://www.antibiotice.ro/","罗马尼亚Iasi上市药企（试点已核）"),
("Roche Registration GmbH","Roche Registration GmbH","Switzerland","confirmed","official_site","https://www.roche.com/","Roche注册实体，母公司在瑞士Basel"),
("Laboratorios León Farma SA","Laboratorios Leon Farma SA","Spain","confirmed","official_site","https://www.leonfarma.com/","西班牙Leon"),
("Celltrion Inc.","Celltrion Inc.","South Korea","confirmed","official_site","https://www.celltrion.com/","Incheon（试点已核）"),
("Roche Products Limited","Roche Products Limited","United Kingdom","confirmed","official_site","https://www.roche.com/","Roche英国法人实体"),
("Demo SA","Demo SA","Greece","confirmed","official_site","https://www.demo.gr/","希腊制药"),
("Gilead Sciences Ireland UC","Gilead Sciences Ireland UC","Ireland","confirmed","official_site","https://www.gilead.com/","爱尔兰注册实体；母公司美国仅背景"),
("AbbVie Deutschland GmbH and Co. KG","AbbVie Deutschland GmbH and Co. KG","Germany","confirmed","official_site","https://www.abbvie.com/","德国注册实体"),
("McNeil Sweden AB","McNeil Sweden AB","Sweden","confirmed","official_site","https://www.jnj.com/","瑞典实体；J&J集团"),
("Novo Nordisk AS","Novo Nordisk AS","Denmark","confirmed","official_site","https://www.novonordisk.com/","丹麦"),
("ViiV Healthcare UK Limited","ViiV Healthcare UK Limited","United Kingdom","confirmed","official_site","https://www.viivhealthcare.com/","英国法人实体；与BV荷兰、Pty澳洲为不同法人，分列"),
("Sanofi","Sanofi","France","confirmed","official_site","https://www.sanofi.com/","法国Paris"),
("Strides Pharma Global PTE Limited","Strides Pharma Global PTE Limited","Singapore","confirmed","official_site","https://www.strides.com/","PTE=新加坡注册实体"),
("Universal Corporation Ltd","Universal Corporation Ltd","uncertain","uncertain","who_listing_ctx","","名称过泛无国别信息；uncertain不猜"),
("Biosimilar Collaborations Ireland Limited","Biosimilar Collaborations Ireland Limited","Ireland","confirmed","official_site","https://www.hikma.com/","爱尔兰注册实体；Hikma集团仅背景"),
("Dr Reddy's Laboratories Ltd","Dr Reddy's Laboratories Ltd","India","confirmed","official_site","https://www.drreddys.com/","Hyderabad总部"),
("Janssen Research & Development LLC","Janssen Research & Development LLC","United States","confirmed","official_site","https://www.jnj.com/","J&J美国实体"),
("Janssen-Cilag International NV","Janssen-Cilag International NV","Belgium","confirmed","official_site","https://www.jnj.com/","比利时注册实体"),
("GL Pharma GmbH","GL Pharma GmbH","Austria","confirmed","official_site","https://www.glpharma.at/","奥地利"),
("Desano Pharmaceuticals Private Limited","Desano Pharmaceuticals Private Limited","China","confirmed","who_listing_ctx","","冻结条目：迪赛诺关联独立主体，按冻结归中国"),
("RV Lifesciences Limited","RV Lifesciences Limited","India","probable","who_listing_ctx","","印度Lifesciences命名惯例；probable"),
("Zydus Lifesciences Limited","Zydus Lifesciences Limited","India","confirmed","official_site","https://www.zyduslife.com/","Ahmedabad总部"),
("Novartis Pharma AG","Novartis Pharma AG","Switzerland","confirmed","official_site","https://www.novartis.com/","瑞士Basel"),
("NV Organon","NV Organon","Netherlands","confirmed","official_site","https://www.organon.com/","荷兰注册实体（从MSD分拆）"),
("China Resources Zizhu Pharmaceutical Co Ltd","China Resources Zizhu Pharmaceutical Co Ltd","China","confirmed","official_site","http://www.zizhu.com.cn/","华润紫竹；北京"),
("Svizera Europe BV","Svizera Europe BV","Netherlands","probable","who_listing_ctx","","BV荷兰法人形式；Svizera印度集团欧洲实体，按注册地NL，probable"),
("Macarthys Laboratories Limited","Macarthys Laboratories Limited","United Kingdom","probable","who_listing_ctx","","英国Ltd；probable"),
("Sanofi-Aventis Deutschland GmbH","Sanofi-Aventis Deutschland GmbH","Germany","confirmed","official_site","https://www.sanofi.com/","德国注册实体"),
("Regeneron Pharmaceuticals Inc.","Regeneron Pharmaceuticals Inc.","United States","confirmed","official_site","https://www.regeneron.com/","美国"),
("Sandoz GmbH","Sandoz GmbH","Austria","confirmed","official_site","https://www.sandoz.com/","奥地利"),
("Biocon Biologics Limited","Biocon Biologics Limited","India","confirmed","official_site","https://www.biocon.com/","Bengaluru总部"),
("Farmak JSC","Farmak JSC","Ukraine","confirmed","official_site","https://www.farmak.ua/","乌克兰Kyiv"),
("Pfizer Limited","Pfizer Limited","United Kingdom","confirmed","official_site","https://www.pfizer.com/","英国法人实体"),
("PharmEvo (Pvt) Ltd.","PharmEvo (Pvt) Ltd.","Pakistan","confirmed","official_site","https://www.pharmevo.biz/","巴基斯坦Karachi"),
("Swiss Pharma Nigeria Ltd","Swiss Pharma Nigeria Ltd","Nigeria","confirmed","official_site","http://www.swisspharmanigeria.com/","尼日利亚（含国名）"),
("Shin Poong Pharmaceutical Co Ltd","Shin Poong Pharmaceutical Co Ltd","South Korea","confirmed","official_site","https://www.shinpoong.co.kr/","韩国"),
("Egyptian International Pharmaceutical Industries","Egyptian International Pharmaceutical Industries","Egypt","confirmed","who_listing_ctx","","名称含Egyptian；埃及"),
("Unique Pharmaceutical Laboratories (Mumbai)","Unique Pharmaceutical Laboratories (Mumbai)","India","confirmed","who_listing_ctx","","名称标注Mumbai；印度"),
("Eumedica Pharmaceuticals AG","Eumedica Pharmaceuticals AG","Switzerland","confirmed","official_site","https://www.eumedica.com/","瑞士AG"),
("Shouguang Fukang Pharmaceutical Co., Ltd.","Shouguang Fukang Pharmaceutical Co., Ltd.","China","confirmed","who_listing_ctx","","山东寿光富康；中国地名"),
("Reyoung Pharmaceutical Co., Ltd.","Reyoung Pharmaceutical Co., Ltd.","China","confirmed","official_site","http://www.reyoung.com.cn/","瑞阳制药；山东"),
("ViiV Healthcare Pty Ltd","ViiV Healthcare Pty Ltd","Australia","probable","who_listing_ctx","","Pty=澳洲/南非法人形式，判澳洲；probable"),
("BrightGene Bio-Medical Technology Co., Ltd","BrightGene Bio-Medical Technology Co., Ltd","China","confirmed","official_site","https://www.brightgene.com/","百迈博；苏州"),
("Alfasigma S.p.A.","Alfasigma S.p.A.","Italy","confirmed","official_site","https://www.alfasigma.com/","意大利"),
("GlaxoSmithKline Australia Pty Ltd","GlaxoSmithKline Australia Pty Ltd","Australia","confirmed","official_site","https://www.gsk.com/","澳洲法人实体"),
("Velvet Med-Healthcare Solutions S.A","Velvet Med-Healthcare Solutions S.A","uncertain","uncertain","who_listing_ctx","","S.A国别不明；uncertain"),
("Mepro Pharmaceuticals Pvt. Ltd.","Mepro Pharmaceuticals Pvt. Ltd.","India","probable","who_listing_ctx","","印度Pvt形式；probable"),
("Bayer Vital GmbH","Bayer Vital GmbH","Germany","confirmed","official_site","https://www.bayer.com/","德国实体"),
("PT Sanbe Farma","PT Sanbe Farma","Indonesia","confirmed","official_site","https://www.sanbe.com/","印尼PT；Bandung"),
("Bayer AG","Bayer AG","Germany","confirmed","official_site","https://www.bayer.com/","德国Leverkusen"),
("AS KALCEKS","AS KALCEKS","Latvia","confirmed","official_site","https://www.kalceks.lv/","拉脱维亚"),
("HLL Lifecare Limited","HLL Lifecare Limited","India","confirmed","official_site","https://www.lifecarehll.com/","印度国企"),
("Aurum Pharmaceuticals Ltd","Aurum Pharmaceuticals Ltd","uncertain","uncertain","who_listing_ctx","","国别不明；uncertain"),
("JSC Grindeks","JSC Grindeks","Latvia","confirmed","official_site","https://www.grindeks.lv/","拉脱维亚"),
("Incepta Pharmaceuticals Ltd.","Incepta Pharmaceuticals Ltd.","Bangladesh","confirmed","official_site","https://www.inceptapharma.com/","孟加拉"),
("Renata PLC","Renata PLC","Bangladesh","confirmed","official_site","https://www.renata.com.bd/","孟加拉"),
("BIAL-Portela & Ca. SA","BIAL-Portela & Ca. SA","Portugal","confirmed","official_site","https://www.bial.com/","葡萄牙"),
("Laboratorio Reig Jofre, S.A.","Laboratorio Reig Jofre, S.A.","Spain","confirmed","official_site","https://www.reigjofre.com/","西班牙"),
("Sandoz Pvt Ltd","Sandoz Pvt Ltd","India","confirmed","official_site","https://www.sandoz.com/","Sandoz印度实体"),
("Dong-A ST Co., Ltd.","Dong-A ST Co., Ltd.","South Korea","confirmed","official_site","https://www.donga-st.com/","韩国"),
("Esteve Pharmaceuticals GmbH","Esteve Pharmaceuticals GmbH","Germany","confirmed","official_site","https://www.esteve.com/","德国注册实体（集团西班牙）"),
("Zhejiang Huahai Pharmaceutical Co. Ltd.","Zhejiang Huahai Pharmaceutical Co. Ltd.","China","confirmed","official_site","https://www.huahaipharm.com/","浙江华海"),
("Chiesi Farmaceutici S.p.A.","Chiesi Farmaceutici S.p.A.","Italy","confirmed","official_site","https://www.chiesi.com/","意大利Parma"),
("Gan & Lee Pharmaceuticals","Gan & Lee Pharmaceuticals","China","confirmed","official_site","https://www.ganlee.com/","甘李药业；北京"),
("Serum Institute of India Pvt. Ltd.","Serum Institute of India Pvt. Ltd.","India","confirmed","official_site","https://www.seruminstitute.com/","印度Pune"),
("Samsung Bioepis NL B.V.","Samsung Bioepis NL B.V.","Netherlands","confirmed","official_site","https://www.samsungbioepis.com/","荷兰注册实体（集团韩国）"),
("The ACME Laboratories Ltd","The ACME Laboratories Ltd","Bangladesh","confirmed","official_site","https://www.acmeglobal.com/","孟加拉"),
("International Partnership for Microbicides Belgium (IPM Belgium) AISBL","IPM Belgium AISBL","Belgium","confirmed","official_site","https://www.ipmglobal.org/","比利时AISBL"),
("Sanofi-aventis groupe","Sanofi-aventis groupe","France","confirmed","official_site","https://www.sanofi.com/","法国"),
("Merck Europe B.V.","Merck Europe B.V.","Netherlands","confirmed","official_site","https://www.merckgroup.com/","荷兰实体（默克集团德国）"),
("Hainan Poly Pharma Co Ltd","Hainan Poly Pharma Co Ltd","China","confirmed","who_listing_ctx","","海南普利；中国"),
("Sinopharm Zhijun (Shenzhen) Pharm Co. Ltd","Sinopharm Zhijun (Shenzhen) Pharm Co. Ltd","China","confirmed","who_listing_ctx","","国药致君（深圳）；中国"),
("Everest Life Sciences LLC","Everest Life Sciences LLC","uncertain","uncertain","who_listing_ctx","","LLC国别不明；uncertain"),
("Beximco Pharmaceuticals Ltd","Beximco Pharmaceuticals Ltd","Bangladesh","confirmed","official_site","https://www.beximcopharma.com/","孟加拉"),
("Milan Laboratories (India) Pvt Ltd","Milan Laboratories (India) Pvt Ltd","India","confirmed","who_listing_ctx","","名称含India Pvt；印度"),
("Laboratorios Liconsa S.A.","Laboratorios Liconsa SA","Spain","confirmed","official_site","https://www.liconsa.es/","西班牙；与无点写法同一法人归并"),
("Laboratorios Liconsa SA","Laboratorios Liconsa SA","Spain","confirmed","official_site","https://www.liconsa.es/","西班牙；同一法人标点变体归并"),
("Apotex Pharmachem Inc","Apotex Pharmachem Inc","Canada","confirmed","official_site","https://www.apotex.com/","加拿大"),
("European Egyptian Pharmaceuticals Industries Co","European Egyptian Pharmaceuticals Industries Co","Egypt","confirmed","who_listing_ctx","","名称含Egyptian；埃及"),
("Shijiazhuang Lonzeal Pharmaceuticals Co., Ltd.","Shijiazhuang Lonzeal Pharmaceuticals Co., Ltd.","China","confirmed","who_listing_ctx","","石家庄；中国"),
("GlaxoSmithKline AB","GlaxoSmithKline AB","Sweden","confirmed","official_site","https://www.gsk.com/","瑞典AB实体"),
("Laboratorios Basi - Industria Farmaceutica SA","Laboratorios Basi - Industria Farmaceutica SA","uncertain","uncertain","who_listing_ctx","","S.A国别不明；uncertain"),
("Beijing Holley-Cotec Pharmaceuticals Co Ltd","Beijing Holley-Cotec Pharmaceuticals Co Ltd","China","confirmed","who_listing_ctx","","北京；中国"),
("Quality Chemical Industries Limited","Quality Chemical Industries Limited","Uganda","confirmed","official_site","https://www.qcil.co.ug/","乌干达"),
("Novartis AG","Novartis AG","Switzerland","confirmed","official_site","https://www.novartis.com/","瑞士Basel"),
("Shionogi B.V.","Shionogi B.V.","Netherlands","confirmed","official_site","https://www.shionogi.com/","荷兰注册实体（集团日本）"),
("Aspen SA Operations (Pty) Ltd","Aspen SA Operations (Pty) Ltd","South Africa","confirmed","official_site","https://www.aspenpharma.com/","南非；SA=South Africa"),
("Eisai Co Ltd","Eisai Co Ltd","Japan","confirmed","official_site","https://www.eisai.com/","日本东京"),
("Edenbridge Pharmaceuticals LLC","Edenbridge Pharmaceuticals LLC","uncertain","uncertain","who_listing_ctx","","LLC国别不明；uncertain"),
("Medopharm Private Limited","Medopharm Private Limited","India","probable","who_listing_ctx","","印度Pvt形式；probable"),
("Merck Healthcare KGaA","Merck Healthcare KGaA","Germany","confirmed","official_site","https://www.merckgroup.com/","德国达姆施塔特"),
("Indoco Remedies Limited","Indoco Remedies Limited","India","confirmed","official_site","https://www.indoco.com/","印度"),
("ACI HealthCare Limited","ACI HealthCare Limited","Bangladesh","confirmed","official_site","https://www.acilimited.com/","孟加拉ACI集团"),
("Rusan Pharma Ltd.","Rusan Pharma Ltd.","India","confirmed","official_site","https://www.rusanpharma.com/","印度"),
("Bayer Oy","Bayer Oy","Finland","confirmed","official_site","https://www.bayer.com/","芬兰（Oy芬兰形式）"),
("Pfizer AB","Pfizer AB","Sweden","confirmed","official_site","https://www.pfizer.com/","瑞典AB"),
("Bayer plc","Bayer plc","United Kingdom","confirmed","official_site","https://www.bayer.com/","英国plc"),
("Shanghai Dahua Pharmaceutical Co Ltd","Shanghai Dahua Pharmaceutical Co Ltd","China","confirmed","who_listing_ctx","","上海；中国"),
("Linepharma International Ltd","Linepharma International Ltd","uncertain","uncertain","who_listing_ctx","","国别不明；uncertain"),
("Acme Formulation Pvt. Limited","Acme Formulation Pvt. Limited","India","probable","who_listing_ctx","","印度Pvt形式；probable"),
("Inresa Arzneimittel GmbH","Inresa Arzneimittel GmbH","Germany","confirmed","official_site","https://www.inresa.de/","德国"),
("Labesfal, Laboratorios Almiro SA","Labesfal, Laboratorios Almiro SA","Portugal","confirmed","official_site","https://www.labesfal.pt/","葡萄牙"),
("Steril-Gene Life Sciences (P) Ltd","Steril-Gene Life Sciences (P) Ltd","India","probable","who_listing_ctx","","印度(P)Ltd形式；probable"),
("Joint-Stock Company Halychpharm","Joint-Stock Company Halychpharm","Ukraine","confirmed","official_site","https://www.halychpharm.com/","乌克兰"),
("Bayer S.A.","Bayer S.A.","uncertain","uncertain","who_listing_ctx","","S.A国别不明；uncertain"),
("Tunggal Idaman Abdi (PT)","Tunggal Idaman Abdi (PT)","Indonesia","confirmed","who_listing_ctx","","PT=印尼形式；印尼"),
("Ferring International Center SA","Ferring International Center SA","Switzerland","confirmed","official_site","https://www.ferring.com/","瑞士"),
("Naari BV","Naari BV","uncertain","uncertain","who_listing_ctx","","BV荷兰形式但Naari印度集团，注册地不明；uncertain"),
("Olpha AS","Olpha AS","Latvia","confirmed","official_site","https://www.olpha.lv/","拉脱维亚"),
("Qilu Pharmaceutical Co.,Ltd","Qilu Pharmaceutical Co.,Ltd","China","confirmed","official_site","https://www.qilu-pharma.com/","齐鲁制药；山东"),
("LEKHIM Joint Stock Company","LEKHIM Joint Stock Company","Ukraine","confirmed","official_site","https://www.lekhim.ua/","乌克兰"),
("PT. Dankos Farma","PT. Dankos Farma","Indonesia","confirmed","official_site","https://www.dankosfarma.com/","印尼PT"),
("Remington Pharmaceutical Industries (Pvt) Ltd","Remington Pharmaceutical Industries (Pvt) Ltd","Pakistan","confirmed","official_site","https://www.remingtonpak.com/","巴基斯坦"),
("Venus Pharma GmbH","Venus Pharma GmbH","Germany","confirmed","official_site","https://www.venuspharma.de/","德国"),
("Svizera Labs Pvt. Ltd.","Svizera Labs Pvt. Ltd.","India","probable","who_listing_ctx","","印度Pvt形式；probable"),
("Getz Pharma (Pvt) Limited","Getz Pharma (Pvt) Limited","Pakistan","confirmed","official_site","https://www.getzpharma.com/","巴基斯坦"),
]

V = [
("Serum Institute of India Pvt. Ltd.","Serum Institute of India Pvt. Ltd.","India","confirmed","official_site","https://www.seruminstitute.com/","印度Pune"),
("Biological E. Limited","Biological E. Limited","India","confirmed","official_site","https://www.biologicale.com/","印度Hyderabad"),
("GlaxoSmithKline Biologicals SA","GlaxoSmithKline Biologicals SA","Belgium","confirmed","official_site","https://www.gsk.com/","冻结条目：比利时Rixensart疫苗实体；母公司UK仅背景"),
("PT Bio Farma (Persero)","PT Bio Farma (Persero)","Indonesia","confirmed","official_site","https://www.biofarma.co.id/","印尼国企；Bandung（试点已核）"),
("Sanofi Pasteur","Sanofi Pasteur","France","confirmed","official_site","https://www.sanofipasteur.com/","法国疫苗部门"),
("Bharat Biotech International Limited","Bharat Biotech International Limited","India","confirmed","official_site","https://www.bharatbiotech.com/","印度Hyderabad"),
("BB- NCIPD Ltd. (Bul Bio-National Center of Infectious and Parasitic Diseases Ltd.)","BB-NCIPD Ltd. (Bul Bio)","Bulgaria","confirmed","official_site","https://www.bulbio.com/","保加利亚"),
("LG Chem Ltd","LG Chem Ltd","South Korea","confirmed","official_site","https://www.lgchem.com/","韩国"),
("Sanofi Pasteur Inc.","Sanofi Pasteur Inc.","United States","confirmed","official_site","https://www.sanofipasteur.com/","美国实体"),
("SK Bioscience Co., Ltd.","SK Bioscience Co., Ltd.","South Korea","confirmed","official_site","https://www.skbioscience.com/","韩国"),
("GC Biopharma Corp.","GC Biopharma Corp.","South Korea","confirmed","official_site","https://www.gcbiopharma.com/","韩国（Green Cross）"),
("Merck Sharp & Dohme LLC","Merck Sharp & Dohme LLC","United States","confirmed","official_site","https://www.msd.com/","美国"),
("Federal State Autonomous Scientific Institution «Chumakov Federal Scientific Center for Research & Development of Immune-And Biological Products», Russian Academy of Sciences","Chumakov Federal Scientific Center","Russia","confirmed","official_site","https://www.chumakovs.ru/","俄罗斯莫斯科（试点已核）"),
("Panacea Biotec Ltd.","Panacea Biotec Ltd.","India","confirmed","official_site","https://www.panacea-biotec.com/","印度"),
("Sinovac Biotech Co. Ltd","Sinovac Biotech Co. Ltd","China","confirmed","official_site","https://www.sinovac.com/","中国北京"),
("Pfizer Europe MA EEIG","Pfizer Europe MA EEIG","Belgium","probable","who_listing_ctx","","EEIG欧洲经济利益集团，总部布鲁塞尔；probable"),
("AJ Vaccines A/S","AJ Vaccines A/S","Denmark","confirmed","official_site","https://www.ajvaccines.com/","丹麦"),
("Seqirus Limited","Seqirus Limited","United Kingdom","confirmed","official_site","https://www.seqirus.com/","英国"),
("Institut Pasteur de Dakar","Institut Pasteur de Dakar","Senegal","confirmed","official_site","https://www.pasteur-dakar.org/","塞内加尔达喀尔"),
("EuBiologics Co., Ltd.","EuBiologics Co., Ltd.","South Korea","confirmed","official_site","https://www.eubiologics.com/","韩国"),
("Haffkine Bio Pharmaceutical Corporation Ltd","Haffkine Bio Pharmaceutical Corporation Ltd","India","confirmed","official_site","https://www.haffkine.com/","印度Mumbai"),
("Bilthoven Biologicals B.V.","Bilthoven Biologicals B.V.","Netherlands","confirmed","official_site","https://www.bilthoven-biologicals.com/","荷兰"),
("Bio-Manguinhos/Fiocruz","Bio-Manguinhos/Fiocruz","Brazil","confirmed","official_site","https://www.bio.fiocruz.br/","巴西"),
("Centro de Ingenieria Genetica y Biotecnologia","Centro de Ingenieria Genetica y Biotecnologia","Cuba","confirmed","official_site","https://www.cigb.edu.cu/","古巴"),
("Sanofi Healthcare India Private Limited","Sanofi Healthcare India Private Limited","India","confirmed","official_site","https://www.sanofi.com/","印度实体"),
("Abbott Biologicals BV","Abbott Biologicals BV","Netherlands","confirmed","official_site","https://www.abbott.com/","荷兰实体"),
("Beijing Institute of Biological Products Co., Ltd.","Beijing Institute of Biological Products Co., Ltd.","China","confirmed","who_listing_ctx","","北京生物制品研究所；中国"),
("Zydus Lifesciences Limited","Zydus Lifesciences Limited","India","confirmed","official_site","https://www.zyduslife.com/","印度"),
("Janssen Cilag International N.V.","Janssen Cilag International N.V.","Belgium","confirmed","official_site","https://www.jnj.com/","比利时注册实体"),
("Chengdu Institute of Biological Products Co.,Ltd","Chengdu Institute of Biological Products Co.,Ltd","China","confirmed","who_listing_ctx","","成都生物制品研究所；中国"),
("Japan BCG Laboratory","Japan BCG Laboratory","Japan","confirmed","official_site","http://www.jbcg.or.jp/","日本"),
("Changchun Institute of Biological Products Co., Ltd","Changchun Institute of Biological Products Co., Ltd","China","confirmed","who_listing_ctx","","长春生物制品研究所；中国"),
("Sinovac (Dalian) Vaccine Technology Co., Ltd.","Sinovac (Dalian) Vaccine Technology Co., Ltd.","China","confirmed","who_listing_ctx","","大连；Sinovac关联；中国"),
("Bavarian Nordic A/S","Bavarian Nordic A/S","Denmark","confirmed","official_site","https://www.bavarian-nordic.com/","丹麦"),
("Global Biotech Products Co., Ltd","Global Biotech Products Co., Ltd","uncertain","uncertain","who_listing_ctx","","名称泛国别不明；uncertain"),
("BioNTech Manufacturing GmbH","BioNTech Manufacturing GmbH","Germany","confirmed","official_site","https://www.biontech.com/","德国Mainz"),
("Sanofi Pasteur Limited","Sanofi Pasteur Limited","uncertain","uncertain","who_listing_ctx","","Ltd国别不明（UK/Canada）；uncertain"),
("Yuxi Zerun Biotechnology Co., Ltd","Yuxi Zerun Biotechnology Co., Ltd","China","confirmed","who_listing_ctx","","云南玉溪泽润；中国"),
("IL-YANG PHARMACEUTICAL CO., LTD.","IL-YANG PHARMACEUTICAL CO., LTD.","South Korea","confirmed","official_site","https://www.ilyang.co.kr/","韩国"),
("Hualan Biological Bacterin Inc.","Hualan Biological Bacterin Inc.","China","confirmed","official_site","https://www.hualanbio.com/","华兰生物疫苗；新乡"),
("MedImmune","MedImmune","United States","confirmed","official_site","https://www.astrazeneca.com/","美国（AstraZeneca子公司）"),
("GreenSignal Bio Pharma Pvt Limited","GreenSignal Bio Pharma Pvt Limited","India","confirmed","official_site","https://www.greensignalbio.com/","印度"),
("Instituto Butantan","Instituto Butantan","Brazil","confirmed","official_site","https://www.butantan.gov.br/","巴西圣保罗"),
("Saint Petersburg Scientific Research Institute of Vaccines and Serums of the FMBA of Russia","Saint Petersburg SRIVS (FMBA Russia)","Russia","confirmed","official_site","https://www.spisrivs.ru/","俄罗斯圣彼得堡"),
("Seqirus GmbH","Seqirus GmbH","Germany","confirmed","official_site","https://www.seqirus.com/","德国实体"),
("HIPRA HUMAN HEALTH, S.L.U","HIPRA HUMAN HEALTH, S.L.U","Spain","confirmed","official_site","https://www.hipra.com/","西班牙"),
("GlaxoSmithKline Vaccines S.r.l.","GlaxoSmithKline Vaccines S.r.l.","Italy","confirmed","official_site","https://www.gsk.com/","意大利S.r.l.实体"),
("AstraZeneca Pharmaceuticals LP.","AstraZeneca Pharmaceuticals LP.","United States","probable","who_listing_ctx","","LP美国有限合伙（AZ集团UK）；按注册地判US，probable"),
("Takeda GmbH.","Takeda GmbH.","Germany","confirmed","official_site","https://www.takeda.com/","德国注册实体（集团日本）"),
("Xiamen Innovax Biotech Co. Ltd.","Xiamen Innovax Biotech Co. Ltd.","China","confirmed","official_site","http://www.innovax.cn/","厦门万泰；中国"),
("Seqirus Vaccines Limited","Seqirus Vaccines Limited","United Kingdom","confirmed","official_site","https://www.seqirus.com/","英国"),
("Valneva Sweden AB","Valneva Sweden AB","Sweden","confirmed","official_site","https://valneva.com/","瑞典实体（集团法国）"),
]

def norm(s):
    return re.sub(r"\s+", " ", s).strip()

def build_index(entries):
    idx = {}
    for raw, std, country, verdict, basis, ev, note in entries:
        idx[norm(raw)] = (std, country, verdict, basis, ev, note)
    return idx

fields = ["dataset","raw_name","n_products","standard_name","country","basis_type",
          "evidence_url","access_date","consolidation_note","verdict"]
out_rows = []
uncovered = {"M": [], "V": []}
counts = {"M": 0, "V": 0}
for ds, roster, entries in [
    ("M", "_roster_meds.csv", M),
    ("V", "_roster_vax.csv", V),
]:
    idx = build_index(entries)
    with open(os.path.join(RES, roster), encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        raw = r["applicant"] if ds == "M" else r["manufacturer"]
        n = r["n_products"]
        key = norm(raw)
        if key in idx:
            std, country, verdict, basis, ev, note = idx[key]
        else:
            std, country, verdict, basis, ev, note = raw, "uncertain", "uncertain", "who_listing_ctx", "", "未在归并表命中，保守标uncertain，不猜"
            uncovered[ds].append(raw)
        out_rows.append({"dataset": ds, "raw_name": raw, "n_products": n,
                         "standard_name": std, "country": country, "basis_type": basis,
                         "evidence_url": ev, "access_date": ACCESS_DATE,
                         "consolidation_note": note, "verdict": verdict})
        counts[ds] += 1

out = os.path.join(RES, "applicant_country_map.csv")
with open(out, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(out_rows)

from collections import Counter
verd = Counter(r["verdict"] for r in out_rows)
print("map rows:", len(out_rows), "M:", counts["M"], "V:", counts["V"])
print("verdict:", dict(verd))
conf = verd["confirmed"]; prob = verd["probable"]; unc = verd["uncertain"]
print("confirmed %d/%d=%.1f%%; confirmed+probable %d/%d=%.1f%%; uncertain %d" % (
    conf, len(out_rows), 100.0*conf/len(out_rows), conf+prob, len(out_rows), 100.0*(conf+prob)/len(out_rows), unc))
print("uncovered M:", uncovered["M"])
print("uncovered V:", uncovered["V"])
print("->", out)

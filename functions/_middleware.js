// Cloudflare Pages Edge Middleware — Universal Redirect Engine
// Supports unlimited redirects with zero 100-rule limit bottlenecks

const REDIRECTS_301 = {
  "/sightcare-review": "/visiflora-review/",
  "/nervogen-review": "/nervogen-pro-review/",
  "/nervefresh-review": "/nerve-fresh-review/",
  "/authors/marcus-vance": "/editorial-standards/",
  "/authors/marcus-vance-md": "/editorial-standards/",
  "/authors/sarah-lin": "/authors/",
  "/01_Pagina_Inicial_Portal_Home.html": "/",
  "/02_Artigo_1_Elixir_7_Segundos.html": "/morning-routine/",
  "/03_Artigo_2_Nagano_Completo_Com_Fotos.html": "/nagano-tonic-review/",
  "/articles/02_Artigo_1_Elixir_7_Segundos.html": "/morning-routine/",
  "/articles/02_Artigo_1_Elixir_7_Segundos": "/morning-routine/",
  "/articles/03_Artigo_2_Nagano_Completo_Com_Fotos.html": "/nagano-tonic-review/",
  "/articles/03_Artigo_2_Nagano_Completo_Com_Fotos": "/nagano-tonic-review/",
  "/articles/prodentim-special-report.html": "/prodentim-report/",
  "/articles/prodentim-special-report": "/prodentim-report/",
  "/articles/sugar-defender-guide.html": "/sugar-defender-guide/",
  "/articles/sugar-defender-guide": "/sugar-defender-guide/",
  "/articles/yusleep-deep-sleep-report.html": "/yusleep-deep-rest-report/",
  "/articles/yusleep-deep-sleep-report": "/yusleep-deep-rest-report/",
  "/sugar-defender-report": "/sugar-defender-review/",
  "/yusleep-report": "/yusleep-review/",
  "/primebiome-report": "/primebiome-gut-skin-axis-report/",
  "/kerassentials-fungus-report": "/kerassentials-nail-fungus-report/",
  "/nanodefense-pro-nanotech-report": "/nanodefense-pro-nanotechnology-report/",
  "/synaptigen-cognitive-clarity-report": "/synaptigen-memory-formula-report/",
  "/metanail-complex-audit-report": "/metanail-complex-nail-fungus-report/",
  "/nitric-boost-ultra-vitality-report": "/nitric-boost-ultra-erection-formula-report/",
  "/editorial-standards.html": "/editorial-standards/",
  "/editorial-policy": "/editorial-standards/",
  "/editorial-policy.html": "/editorial-standards/",
  "/author": "/authors/",
  "/claire/teeth-reset": "/claire/oral-microbiome-teeth-reset/",
  "/legal/privacy-policy.html": "/privacy/",
  "/legal/privacy-policy": "/privacy/",
  "/privacy-policy.html": "/privacy/",
  "/privacy-policy": "/privacy/",
  "/disclaimer/privacy-policy.html": "/privacy/",
  "/terms/privacy-policy.html": "/privacy/",
  "/legal/terms-of-service.html": "/terms/",
  "/legal/terms-of-service": "/terms/",
  "/terms-of-service.html": "/terms/",
  "/terms-of-service": "/terms/",
  "/disclaimer/terms-of-service.html": "/terms/",
  "/privacy/terms-of-service.html": "/terms/",
  "/legal/affiliate-disclosure.html": "/disclosure/",
  "/legal/affiliate-disclosure": "/disclosure/",
  "/affiliate-disclosure.html": "/disclosure/",
  "/affiliate-disclosure": "/disclosure/",
  "/disclaimer/affiliate-disclosure.html": "/disclosure/",
  "/privacy/affiliate-disclosure.html": "/disclosure/",
  "/legal/fda-disclaimer.html": "/disclaimer/",
  "/legal/fda-disclaimer": "/disclaimer/",
  "/fda-disclaimer.html": "/disclaimer/",
  "/fda-disclaimer": "/disclaimer/",
  "/legal/contact.html": "/contact/",
  "/legal/contact": "/contact/",
  "/contact.html": "/contact/",
  "/claire/shop": "/shop/",
  "/boutique": "/shop/",
  "/coloring": "/shop/somatic-calm-coloring-book",
  "/calm-coloring": "/shop/somatic-calm-coloring-book",
  "/claire-coloring": "/shop/somatic-calm-coloring-book",
  "/creativity": "/shop/creativity-and-self-care/",
  "/self-care": "/shop/creativity-and-self-care/",
  "/shop/creativity": "/shop/creativity-and-self-care/",
  "/sleep": "/shop/evening-peace/",
  "/evening-peace": "/shop/evening-peace/",
  "/shop/sleep": "/shop/evening-peace/",
  "/advanced-amino-formula-report": "/advanced-amino-review/",
  "/advanced-collagen-plus-report": "/advanced-collagen-review/",
  "/advanced-joint-support-report": "/advanced-joint-review/",
  "/advanced-memory-formula-guide": "/advanced-memory-review/",
  "/all-day-slimming-tea-report": "/all-day-slimming-tea-review/",
  "/audifort-hearing-support-report": "/audifort-review/",
  "/cardioslim-tea-cardio-support-report": "/cardioslim-tea-review/",
  "/circo2-nitric-oxide-report": "/circo2-review/",
  "/cleansesana-gut-reboot": "/cleansesana-review/",
  "/dentabiome-oral-postbiotic-report": "/dentabiome-review/",
  "/femicore-pelvic-health-report": "/femicore-review/",
  "/fimavyn-metabolic-activation-report": "/fimavyn-review/",
  "/java-burn-coffee-ritual-report": "/java-burn-review/",
  "/joint-eternal-mobility-report": "/joint-eternal-review/",
  "/joint-genesis-synovial-fluid-report": "/joint-genesis-review/",
  "/kerassentials-nail-fungus-report": "/kerassentials-review/",
  "/ketosana-metabolic-report": "/ketosana-review/",
  "/liv-pure-liver-fat-burning-report": "/liv-pure-review/",
  "/lymphtonic-drainage-report": "/lymphtonic-review/",
  "/metanail-complex-nail-fungus-report": "/metanail-review/",
  "/nanodefense-pro-nanotechnology-report": "/nanodefense-pro-review/",
  "/neotonics-skin-gut-report": "/neotonics-review/",
  "/neurovera-brain-clarity-report": "/neurovera-review/",
  "/nitric-boost-ultra-erection-formula-report": "/nitric-boost-review/",
  "/phytomem-memory-formula-report": "/phytomem-review/",
  "/primebiome-gut-skin-axis-report": "/primebiome-review/",
  "/prodentim-report": "/prodentim-review/",
  "/prostavive-prostate-health-report": "/prostavive-review/",
  "/spartamax-vitality-gummies-report": "/spartamax-review/",
  "/synaptigen-memory-formula-report": "/synaptigen-review/",
  "/synevra-lift-and-lock-report": "/synevra-review/",
  "/visiflora-vision-report": "/visiflora-review/",
  "/yusleep-deep-rest-report": "/yusleep-review/",
  "/sugar-defender-guide": "/sugar-defender-review/",
  "/staging/corevital-burn": "/corevital-burn-review/",
  "/advanced-amino-cellular-secret": "/advanced-amino-review/",
  "/advanced-collagen-firmness-secret": "/advanced-collagen-review/",
  "/advanced-joint-cucumbers-secret": "/advanced-joint-review/",
  "/advanced-memory-brain-secret": "/advanced-memory-review/",
  "/alldayslimming-tea-detox-secret": "/all-day-slimming-tea-review/",
  "/audifort-hearing-clarity-secret": "/audifort-review/",
  "/cardioslim-tea-cardio-secret": "/cardioslim-tea-review/",
  "/circo2-nitric-oxide-secret": "/circo2-review/",
  "/cleansesana-colon-waste-secret": "/cleansesana-review/",
  "/corevital-berberine-burn-secret": "/corevital-burn-review/",
  "/dentabiome-postbiotic-mouth-secret": "/dentabiome-review/",
  "/femicore-pelvic-floor-secret": "/femicore-review/",
  "/fimavyn-metabolic-drops-secret": "/fimavyn-review/",
  "/glucotrust-sleep-glucose-secret": "/glucotrust-review/",
  "/javaburn-morning-coffee-secret": "/java-burn-review/",
  "/joint-eternal-mobility-secret": "/joint-eternal-review/",
  "/jointgenesis-synovial-fluid-secret": "/joint-genesis-review/",
  "/kerassentials-nail-clear-secret": "/kerassentials-review/",
  "/ketosana-metabolic-drops-secret": "/ketosana-review/",
  "/livpure-liver-purification-secret": "/liv-pure-review/",
  "/lymphtonic-drainage-secret": "/lymphtonic-review/",
  "/metanail-20in1-complex-secret": "/metanail-review/",
  "/nagano-japanese-tonic-secret": "/nagano-tonic-review/",
  "/nanodefense-nanotech-drops-secret": "/nanodefense-pro-review/",
  "/neotonics-gut-skin-secret": "/neotonics-review/",
  "/neurovera-nerve-calm-secret": "/neurovera-review/",
  "/nitricboost-male-stamina-secret": "/nitric-boost-review/",
  "/phytomem-memory-recall-secret": "/phytomem-review/",
  "/primebiome-gut-dermal-secret": "/primebiome-review/",
  "/prodentim-purple-mineral-secret": "/prodentim-review/",
  "/prostavive-prostate-flow-secret": "/prostavive-review/",
  "/spartamax-male-vitality-secret": "/spartamax-review/",
  "/sugar-defender-glucose-secret": "/sugar-defender-review/",
  "/synaptigen-synapse-clarity-secret": "/synaptigen-review/",
  "/synevra-lift-and-lock-secret": "/synevra-review/",
  "/visiflora-eye-retina-secret": "/visiflora-review/",
  "/yusleep-deep-rest-secret": "/yusleep-review/"
};

const REDIRECTS_302 = {
  "/go/glucotrust-dtc": "https://getglucotrust.me/dtc/?aff_id=415194&subid=dhr",
  "/go/glucotrust-tsl": "https://getglucotrust.me/?aff_id=415194&subid=dhr",
  "/go/glucotrust-vsl": "https://getglucotrust.me/discovery/?aff_id=415194&subid=dhr",
  "/go/glucotrust-noex": "https://getglucotrust.me/discovery-noex?aff_id=415194&subid=dhr",
  "/go/glucotrust-noau": "https://getglucotrust.me/discovery-noau?aff_id=415194&subid=dhr",
  "/go/glucosana": "https://myglucosana.com/en/glucosana-dtc-bb-fe?aff=eusimar72&cam=dhr",
  "/go/nervesana": "https://nervesana.com/en/nervesana-dtc-bb-fe?aff=eusimar72&cam=dhr",
  "/go/nervesana-de": "https://nervesana.com/nervesana-dtc-bb-fe?aff=eusimar72&cam=dhr",
  "/go/nervesana-es": "https://nervesana.com/es/nervesana-dtc-bb-fe?aff=eusimar72&cam=dhr",
  "/go/nervesana-fr": "https://nervesana.com/fr/nervesana-dtc-bb-fe?aff=eusimar72&cam=dhr",
  "/nervesana": "https://nervesana.com/en/nervesana-dtc-bb-fe?aff=eusimar72&cam=dhr",
  "/go/glucosana-cart": "https://myglucosana.com/en/glucosana-dtc-bb-fe?aff=eusimar72&cam=dhr",
  "/go/glucosana-de": "https://myglucosana.com/glucosana-dtc-bb-fe?aff=eusimar72&cam=dhr",
  "/go/glucosana-de-vsl": "https://myglucosana.com/glucosana-vsl-fe?aff=eusimar72&cam=dhr",
  "/go/glucosana-fr": "https://myglucosana.com/fr/glucosana-dtc-bb-fe?aff=eusimar72&cam=dhr",
  "/go/prostadine-tsl": "https://theprostadine.com/text.php?aff_id=543234&subid=dhr",
  "/go/prostadine-vsl": "https://theprostadine.com/video.php?aff_id=543234&subid=dhr",
  "/go/prostadine-dtc": "https://theprostadine.com/start/index.php?aff_id=543234&subid=dhr",
  "/go/prostadine": "https://theprostadine.com/text.php?aff_id=543234&subid=dhr",
  "/go/gluco6": "https://17cda18rukgc8q6ezjej8t2q4k.hop.clickbank.net",
  "/go/pineal-xt-tsl": "https://pxt.pinealxt.com/byg/presentation/tsl.php?aff_id=12162&subid=dhr",
  "/go/pineal-xt-vsl": "https://pxt.pinealxt.com/byg/presentation/index.php?aff_id=12162&subid=dhr",
  "/go/pineal-xt": "https://pxt.pinealxt.com/byg/presentation/tsl.php?aff_id=12162&subid=dhr",
  "/go/pinealxt": "https://pxt.pinealxt.com/byg/presentation/tsl.php?aff_id=12162&subid=dhr",
  "/go/mitolyn": "https://hop.clickbank.net/?affiliate=eusimar72&vendor=mitolyn",
  "/go/advanced-joint": "https://www.advancedbionutritionals.com/DS24/Advanced-Joint/Beat-Joint-Pain-With-Cucumbers.htm#aff=eusimar72",
  "/go/advanced-amino": "https://www.digistore24.com/redir/472629/eusimar72/",
  "/go/advanced-collagen": "https://www.advancedbionutritionals.com/DS24/Collagen/This-Simple-10-Second-Kitchen-Test/HD.htm#aff=eusimar72",
  "/go/advanced-memory": "https://www.digistore24.com/redir/599473/eusimar72/",
  "/go/all-day-slimming-tea": "https://fed7803okemiewb5p6zakhpmdh.hop.clickbank.net",
  "/go/nanodefense": "https://nanodefensepro24.com/text.php#aff=eusimar72",
  "/go/sugar-defender": "https://1bb1cc1ek8qf8sbh84dll9uk5s.hop.clickbank.net",
  "/go/nervogen": "https://thenervogen.com/text.php?aff_id=52706&subid=dhr",
  "/go/nervogen-pro": "https://thenervogen.com/text.php?aff_id=52706&subid=dhr",
  "/go/nervogen-tsl": "https://thenervogen.com/text.php?aff_id=52706&subid=dhr",
  "/go/nervogen-vsl": "https://thenervogen.com/video.php?aff_id=52706&subid=dhr",
  "/go/zencortex": "https://zencortex24.com/b/order-now.php?aff_id=189046&subid=dhr",
  "/go/zen-cortex": "https://zencortex24.com/b/order-now.php?aff_id=189046&subid=dhr",
  "/go/prodentim-tsl": "https://8e01330llbokexfevijb-nq74a.hop.clickbank.net",
  "/go/prodentim-vsl": "https://myprodentim101.com/video.php?hop=eusimar72",
  "/go/zencortex-tsl": "https://zencortex24.com/b/order-now.php?aff_id=189046&subid=dhr",
  "/go/zencortex-vsl": "https://zencortex24.com/b/101.php?aff_id=189046&subid=dhr",
  "/go/quietum-plus": "https://826d7czojafjbsci4gomri6d1i.hop.clickbank.net/?cbpage=tsl",
  "/go/quietumplus": "https://826d7czojafjbsci4gomri6d1i.hop.clickbank.net/?cbpage=tsl",
  "/go/quietum": "https://826d7czojafjbsci4gomri6d1i.hop.clickbank.net/?cbpage=tsl",
  "/go/nerve-fresh": "https://secure.nervefresh.com/index-dtc-bg?aff_id=21014&subid=dhr",
  "/go/nervefresh": "https://secure.nervefresh.com/index-dtc-bg?aff_id=21014&subid=dhr",
  "/go/nerve-fresh-vsl": "https://secure.nervefresh.com/index-vsl-bg?aff_id=21014&subid=dhr",
  "/go/nerve-fresh-tsl": "https://secure.nervefresh.com/index-tsl-bg?aff_id=21014&subid=dhr",
  "/go/synogut-tsl": "https://thesynogut.com/text.php?aff_id=182914&subid=dhr",
  "/go/synogut-text": "https://thesynogut.com/text.php?aff_id=182914&subid=dhr",
  "/go/synogut-vsl": "https://thesynogut.com/video.php?aff_id=182914&subid=dhr",
  "/go/synogut": "https://thesynogut.com/video.php?aff_id=182914&subid=dhr",
  "/go/nervecalm-vsl": "https://vitalitylifeblog.com/af/nc/vsl6/l1/?aff_id=276314&subid=dhr",
  "/go/nervecalm": "https://getnervecalm.com/dtc/?aff_id=276314&subid=dhr",
  "/protocol": "https://whop.com/dailyhealthreviewus/cell-renewal-protocol",
  "/apothecary": "https://whop.com/checkout/plan_TQUatv6T9pQQU",
  "/somatic": "https://whop.com/checkout/plan_MTM6NIMtBjqIh",
  "/somatic-reset": "https://whop.com/dailyhealthreviewus/somatic-reset",
  "/go/somatic": "https://whop.com/checkout/plan_MTM6NIMtBjqIh",
  "/cleanse": "https://whop.com/checkout/plan_1jcKUJYSZyL0k",
  "/parasite-cleanse": "https://whop.com/dailyhealthreviewus/parasite-cleanse-blueprint",
  "/go/cleanse": "https://whop.com/checkout/plan_1jcKUJYSZyL0k",
  "/heart": "https://whop.com/checkout/plan_TplaHGlAQH4BO",
  "/blood-pressure": "https://whop.com/dailyhealthreviewus/blood-pressure-protocol",
  "/go/heart": "https://whop.com/checkout/plan_TplaHGlAQH4BO",
  "/arteries": "https://whop.com/checkout/plan_R3KhepBcIF5ue",
  "/clean-arteries": "https://whop.com/dailyhealthreviewus/clean-arteries-protocol",
  "/go/arteries": "https://whop.com/checkout/plan_R3KhepBcIF5ue",
  "/claire/protocol": "https://whop.com/dailyhealthreviewus/cell-renewal-protocol",
  "/go/protocol": "https://whop.com/dailyhealthreviewus/cell-renewal-protocol",
  "/go/aquasculpt": "https://getaquasculpt.com/video/?aff_id=911830&subid=dhr",
  "/aquasculpt": "https://getaquasculpt.com/video/?aff_id=911830&subid=dhr",
  "/go/boostaro": "https://goboostaro.com/video/bg?aff_id=1085582&subid=dhr",
  "/boostaro": "https://goboostaro.com/video/bg?aff_id=1085582&subid=dhr",
  "/go/colestzen": "https://www.trycolestzen.com/dtc?aff_id=10566&subid=dhr",
  "/colestzen": "https://www.trycolestzen.com/dtc?aff_id=10566&subid=dhr",
  "/colestzen-dtc": "https://www.trycolestzen.com/dtc?aff_id=10566&subid=dhr",
  "/go/livarix": "https://www.trylivarix.com/dtc?aff_id=2330&subid=dhr",
  "/livarix": "https://www.trylivarix.com/dtc?aff_id=2330&subid=dhr",
  "/livarix-dtc": "https://www.trylivarix.com/dtc?aff_id=2330&subid=dhr",
  "/go/lymphtonic": "https://19a86z9ovajqhs57bex45l0flv.hop.clickbank.net",
  "/go/audifort": "https://6f9834zioammkt802al5tm4pf5.hop.clickbank.net",
  "/go/neurovera": "https://6fd8bc8jpfkil09mti3fybx058.hop.clickbank.net",
  "/go/femicore": "https://0f72a06krdfg8n52tbm1tdusai.hop.clickbank.net",
  "/go/neotonics": "https://1adc598rkgejfr0fleuao7jm4c.hop.clickbank.net",
  "/go/phytomem": "https://c25f303qn6ign-5duwwht5-s57.hop.clickbank.net",
  "/go/glucotrust": "https://getglucotrust.me/dtc/?aff_id=415194&subid=dhr",
  "/go/femipro": "https://thefemipro.com/text.php?aff_id=43134",
  "/go/provadent": "https://bd1bd32ltbjhjp1mzl33tb-p9b.hop.clickbank.net",
  "/go/igenics": "https://e17d4azgngdp9r7hp6lhl2v6sr.hop.clickbank.net",
  "/go/visiflora": "https://51062z5fucqiis5oqcr2mm151a.hop.clickbank.net",
  "/go/circo2": "https://www.digistore24.com/redir/538693/eusimar72/",
  "/go/memory": "https://www.digistore24.com/redir/599473/eusimar72/",
  "/go/cleansesana": "https://mycleansesana.com/en/cleansesana-pdp-fe?aff=eusimar72&cam=dhr",
  "/cleansesana": "https://mycleansesana.com/en/cleansesana-pdp-fe?aff=eusimar72&cam=dhr",
  "/go/cleansesana-de": "https://cleansesana.com/cleansesana-vsl-fe?aff=eusimar72&cam=dhr",
  "/go/ketosana-de": "https://myketosana.com/ketosana-vsl-fe?aff=eusimar72&cam=dhr",
  "/go/ketosana": "https://myketosana.com/en/ketosana-pdp-fe?aff=eusimar72&cam=dhr",
  "/ketosana": "https://myketosana.com/en/ketosana-pdp-fe?aff=eusimar72&cam=dhr",
  "/go/metabosana": "https://metabosana.com/en/metabosana-pdp-fe?aff=eusimar72&cam=dhr",
  "/metabosana": "https://metabosana.com/en/metabosana-pdp-fe?aff=eusimar72&cam=dhr",
  "/go/metabosana-2bo": "https://metabosana.com/en/metabosana-pdp-fe-2bo?aff=eusimar72&cam=dhr",
  "/go/metabosana-cart": "https://metabosana.com/en/metabosana-dtc-bb-fe?aff=eusimar72&cam=dhr",
  "/go/metabosana-cart-2bo": "https://metabosana.com/en/metabosana-dtc-bb-fe-2bo?aff=eusimar72&cam=dhr",
  "/go/lignesana": "https://myketosana.com/fr/lignesana-pdp-fe?aff=eusimar72&cam=dhr",
  "/go/lignesana-cart": "https://myketosana.com/fr/lignesana-dtc-bb-fe?aff=eusimar72&cam=dhr",
  "/go/floravitasana": "https://mycleansesana.com/fr/floravitasana-pdp-fe?aff=eusimar72&cam=dhr",
  "/go/floravitasana-cart": "https://mycleansesana.com/fr/floravitasana-dtc-bb-fe?aff=eusimar72&cam=dhr",
  "/go/vigorsana": "https://myvigorsana.com/en/vigorsana-pdp-fe?aff=eusimar72&cam=dhr",
  "/go/vigorsana-cart": "https://myvigorsana.com/en/vigorsana-pdp-fe?aff=eusimar72&cam=dhr",
  "/go/vigorsana-en": "https://myvigorsana.com/en/vigorsana-pdp-fe?aff=eusimar72&cam=dhr",
  "/go/vigorsana-fr": "https://myvigorsana.com/fr/vigorsana-pdp-fe?aff=eusimar72&cam=dhr",
  "/go/slimsana": "https://myslimsana.com/en/slimsana-dtc-bb-fe?aff=eusimar72&cam=dhr",
  "/slimsana": "https://myslimsana.com/en/slimsana-dtc-bb-fe?aff=eusimar72&cam=dhr",
  "/go/slimsana-2bo": "https://myslimsana.com/en/slimsana-pdp-fe-2bo?aff=eusimar72&cam=dhr",
  "/go/slimsana-cart": "https://myslimsana.com/en/slimsana-dtc-bb-fe?aff=eusimar72&cam=dhr",
  "/go/slimsana-cart-2bo": "https://myslimsana.com/en/slimsana-dtc-bb-fe-2bo?aff=eusimar72&cam=dhr",
  "/go/slimsana-fr": "https://myslimsana.com/fr/slimsana-dtc-bb-fe?aff=eusimar72&cam=dhr",
  "/go/slimsana-fr-cart": "https://myslimsana.com/fr/slimsana-dtc-bb-fe?aff=eusimar72&cam=dhr",
  "/go/slimsana-de": "https://myslimsana.com/slimsana-dtc-bb-fe?aff=eusimar72&cam=dhr",
  "/go/slimsana-de-vsl": "https://myslimsana.com/slimsana-vsl-fe?aff=eusimar72&cam=dhr",
  "/go/slimsana-de-cart": "https://myslimsana.com/slimsana-dtc-bb-fe?aff=eusimar72&cam=dhr",
  "/go/nagano": "https://06fe0-8qxlbmeo9jfi-fx24x4f.hop.clickbank.net",
  "/go/naganotonic": "https://06fe0-8qxlbmeo9jfi-fx24x4f.hop.clickbank.net",
  "/go/sugardefender": "https://1bb1cc1ek8qf8sbh84dll9uk5s.hop.clickbank.net",
  "/go/prodentim": "https://8e01330llbokexfevijb-nq74a.hop.clickbank.net",
  "/go/slimmingtea": "https://fed7803okemiewb5p6zakhpmdh.hop.clickbank.net",
  "/go/alldayslimmingtea": "https://fed7803okemiewb5p6zakhpmdh.hop.clickbank.net",
  "/go/amino": "https://www.digistore24.com/redir/472629/eusimar72/",
  "/go/advancedamino": "https://www.digistore24.com/redir/472629/eusimar72/",
  "/go/spartamax": "https://getspartamax.com/#aff=eusimar72",
  "/go/cardioslim": "https://964c53zqs8lllzb6dngayqzeq4.hop.clickbank.net",
  "/go/jointsupport": "https://www.advancedbionutritionals.com/DS24/Advanced-Joint/Beat-Joint-Pain-With-Cucumbers.htm#aff=eusimar72",
  "/go/joint-support": "https://www.advancedbionutritionals.com/DS24/Advanced-Joint/Beat-Joint-Pain-With-Cucumbers.htm#aff=eusimar72",
  "/go/collagen": "https://www.advancedbionutritionals.com/DS24/Collagen/This-Simple-10-Second-Kitchen-Test/HD.htm#aff=eusimar72",
  "/go/corevital": "https://fee3bcwkoenpkxc8wj3htv7tas.hop.clickbank.net",
  "/go/yusleep": "https://531ddc6kudhqaw4l-jo6qadvc7.hop.clickbank.net",
  "/go/primebiome": "https://8feeba4gyffmgnd9whq0p3wdii.hop.clickbank.net",
  "/go/fimavyn": "https://69fc860owaqedt88jellbmeu3l.hop.clickbank.net",
  "/go/jointeternal": "https://jointeternal.com/jointreleif/?aff_id=6558&subid=dhr",
  "/go/joint-eternal": "https://jointeternal.com/jointreleif/?aff_id=6558&subid=dhr",
  "/go/prostavive": "https://fdec819gulieco3cyb76w71v3h.hop.clickbank.net",
  "/go/javaburn": "https://6319020gpebhb02coila-kru3j.hop.clickbank.net",
  "/go/kerassentials": "https://mykerassentials24.com/text2.php#aff=eusimar72",
  "/go/nanodefensepro": "https://nanodefensepro24.com/text.php#aff=eusimar72",
  "/go/synaptigen": "https://synaptigen24.com/text.php#aff=eusimar72",
  "/go/metanail": "https://0073349hoglif-b7fgd1xgno6d.hop.clickbank.net",
  "/go/jointgenesis": "https://2f8a5c1kyapodw8dtg-rtcww4w.hop.clickbank.net",
  "/go/synevra": "https://8c500-yjt6pgjy4i5ari275n5t.hop.clickbank.net",
  "/go/nitricboost": "https://trynitricboost.me/t2/dtc?aff_id=158314&subid=dhr",
  "/go/nitric-boost": "https://trynitricboost.me/t2/dtc?aff_id=158314&subid=dhr",
  "/go/livpure": "https://00bb409gwihe9v8cnuxlxzcu4l.hop.clickbank.net",
  "/go/dentabiome": "https://671272-iwcbjcy41kk86g4thhf.hop.clickbank.net",
  "/go/coloring": "https://ko-fi.com/s/a7f796f83f",
  "/buy/coloring": "https://ko-fi.com/s/a7f796f83f",
  "/go/creativity": "https://ko-fi.com/s/96ba770dd8",
  "/buy/creativity": "https://ko-fi.com/s/96ba770dd8",
  "/go/self-care": "https://ko-fi.com/s/96ba770dd8",
  "/buy/self-care": "https://ko-fi.com/s/96ba770dd8",
  "/go/sleep": "https://ko-fi.com/s/29926b474d",
  "/buy/sleep": "https://ko-fi.com/s/29926b474d",
  "/go/evening-peace": "https://ko-fi.com/s/29926b474d",
  "/buy/evening-peace": "https://ko-fi.com/s/29926b474d"
};

const affiliateOfferPaths = Object.keys(REDIRECTS_302).filter(path =>
  path.startsWith('/go/') && !REDIRECTS_302[path].startsWith('https://ko-fi.com/')
);

const affiliateOfferTracking = `<script>
  (() => {
    const offerPaths = new Set(${JSON.stringify(affiliateOfferPaths)});
    function trackOffer(event) {
      const link = event.target.closest?.('a[href]');
      if (!link || typeof window.gtag !== 'function') return;
      const destination = new URL(link.href);
      const path = destination.pathname.replace(/\\/+$/, '');
      if (destination.origin !== location.origin || !offerPaths.has(path)) return;
      window.gtag('event', 'affiliate_offer_click', {
        send_to: 'G-BE7PQXFY9F',
        offer_path: path,
        link_url: destination.origin + path
      });
    }
    document.addEventListener('click', trackOffer, true);
    document.addEventListener('auxclick', event => {
      if (event.button === 1) trackOffer(event);
    }, true);
  })();
</script>`;

// Some French pages pass through a translation layer before reaching the browser.
const normalizeFrenchSpacing = `<script>
  (() => {
    const marker = String.fromCodePoint(0x2581);
    const normalize = node => {
      if (!node.parentElement?.closest('script, style, textarea, pre, code') && node.data.includes(marker)) {
        node.data = node.data.replaceAll(marker, ' ');
      }
    };
    const observer = new MutationObserver(records => {
      for (const record of records) {
        if (record.type === 'characterData') normalize(record.target);
        for (const node of record.addedNodes) {
          if (node.nodeType === Node.TEXT_NODE) {
            normalize(node);
          } else if (node.nodeType === Node.ELEMENT_NODE) {
            const walker = document.createTreeWalker(node, NodeFilter.SHOW_TEXT);
            while (walker.nextNode()) normalize(walker.currentNode);
          }
        }
      }
    });
    observer.observe(document.documentElement, { childList: true, subtree: true, characterData: true });
    document.addEventListener('DOMContentLoaded', () => observer.disconnect(), { once: true });
  })();
</script>`;

export async function onRequest(context) {
  const url = new URL(context.request.url);
  const path = url.pathname.replace(/\/+$/, '') || '/';

  // Permanently retire retired non-US promo route /nutriscan
  if (path === '/nutriscan' || path.startsWith('/nutriscan/')) {
    return new Response('Gone', {
      status: 410,
      headers: {
        'Content-Type': 'text/plain; charset=utf-8',
        'Cache-Control': 'no-store',
        'X-Robots-Tag': 'noindex, nofollow'
      }
    });
  }
  
  // 1. Check Permanent 301 Redirects (SEO Canonicals & Clean Architecture)
  if (REDIRECTS_301[path]) {
    const dest = REDIRECTS_301[path];
    // Guard against infinite redirect loop if current URL already equals dest
    if (url.pathname === dest || url.pathname.replace(/\/+$/, '') === dest.replace(/\/+$/, '')) {
      return context.next();
    }
    const targetUrl = dest.startsWith('http') ? dest : new URL(dest, url.origin).toString();
    return Response.redirect(targetUrl, 301);
  }
  
  // 2. Check Temporary 302 Redirects (Affiliate & Checkout Bridges)
  if (REDIRECTS_302[path]) {
    const dest = REDIRECTS_302[path];
    const targetUrl = dest.startsWith('http') ? dest : new URL(dest, url.origin).toString();
    return new Response(null, {
      status: 302,
      headers: {
        'Location': targetUrl,
        'X-Robots-Tag': 'noindex, nofollow',
        'Cache-Control': 'no-store'
      }
    });
  }
  
  // 2.5 Cookbook R2 Delivery & Stripe Verification Routes
  if (path === '/cookbook/free-pdf') {
    return serveCookbookFreePdf(context.env);
  }
  if (path === '/cookbook/access-status') {
    return handleCookbookAccessStatus(context.request, context.env);
  }
  if (path === '/cookbook/thank-you') {
    return handleCookbookThankYou(context, url);
  }
  if (path.startsWith('/cookbook/files/')) {
    return handleCookbookProtectedFile(context.request, context.env, path.slice('/cookbook/files/'.length));
  }

  const response = await context.next();
  if (url.hostname !== 'dailyhealthreviewus.com' || response.status !== 200 ||
      !response.headers.get('Content-Type')?.includes('text/html')) {
    return response;
  }
  const rewriter = new HTMLRewriter()
    .on('body', { element: body => body.append(affiliateOfferTracking, { html: true }) });
  if (path.startsWith('/fr/')) {
    rewriter.on('head', { element: head => head.prepend(normalizeFrenchSpacing, { html: true }) });
  }
  return rewriter.transform(response);
}

const COOKBOOK_MAIN_PROD = 'prod_VkJFygJEbRN9SZ';
const COOKBOOK_BUMP_PROD = 'prod_VkJFhQuvcatGh9';
const COOKBOOK_UPSELL_PROD = 'prod_VlzX1MuBUMEgd4';
const COOKBOOK_DOWNSELL_PROD = 'prod_VlzYSDzbpgRp6l';
const COOKBOOK_COOKIE_NAME = 'dhr_cb_token';

const COOKBOOK_FILES = {
  '500-healthy-recipes-interactive.pdf': { key: '500-healthy-recipes-interactive.pdf', mask: 1, filename: '500_Healthy_Recipes_Interactive_Edition.pdf' },
  'bonus-01-kitchen-relief-kit.pdf': { key: 'bonus-01-kitchen-relief-kit.pdf', mask: 1, filename: 'Bonus_01_Kitchen_Relief_Kit.pdf' },
  'bonus-02-30-day-meal-plan.pdf': { key: 'bonus-02-30-day-meal-plan.pdf', mask: 1, filename: 'Bonus_02_30_Day_Meal_Plan.pdf' },
  'bonus-03-weekly-shopping-lists.pdf': { key: 'bonus-03-weekly-shopping-lists.pdf', mask: 1, filename: 'Bonus_03_Weekly_Shopping_Lists.pdf' },
  'bump-express-50-card-fridge-pack.pdf': { key: 'bump-express-50-card-fridge-pack.pdf', mask: 2, filename: 'Express_50_Card_Fridge_Pack_4x6.pdf' },
  'upsell-print-binder-edition.pdf': { key: 'upsell-print-binder-edition.pdf', mask: 4, filename: 'Print_And_Binder_Edition_Set.pdf' },
  'downsell-100-recipe-card-deck.pdf': { key: 'downsell-100-recipe-card-deck.pdf', mask: 8, filename: '100_Recipe_Card_Deck_4x6_Printable.pdf' }
};

function parseCookbookCookies(cookieHeader) {
  const out = {};
  if (!cookieHeader) return out;
  for (const part of cookieHeader.split(';')) {
    const idx = part.indexOf('=');
    if (idx > 0) {
      out[part.slice(0, idx).trim()] = decodeURIComponent(part.slice(idx + 1).trim());
    }
  }
  return out;
}

function toHex(buffer) {
  return Array.from(new Uint8Array(buffer)).map((b) => b.toString(16).padStart(2, '0')).join('');
}

function timingSafeEqualStr(a, b) {
  if (typeof a !== 'string' || typeof b !== 'string' || a.length !== b.length) return false;
  let diff = 0;
  for (let i = 0; i < a.length; i++) diff |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return diff === 0;
}

async function hmacHex(secret, message) {
  const enc = new TextEncoder();
  const key = await crypto.subtle.importKey('raw', enc.encode(secret), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  const sig = await crypto.subtle.sign('HMAC', key, enc.encode(message));
  return toHex(sig);
}

async function signCookbookToken(secret, exp, mask) {
  const payload = `${exp}.${mask}`;
  const sig = await hmacHex(secret, payload);
  return `${payload}.${sig}`;
}

async function verifyCookbookToken(secret, token) {
  if (!secret || !token) return null;
  const parts = token.split('.');
  if (parts.length !== 3) return null;
  const exp = Number(parts[0]);
  const mask = Number(parts[1]);
  if (!Number.isFinite(exp) || !Number.isFinite(mask) || exp <= Math.floor(Date.now() / 1000) || mask <= 0) {
    return null;
  }
  const expected = await hmacHex(secret, `${parts[0]}.${parts[1]}`);
  if (!timingSafeEqualStr(expected, parts[2])) return null;
  return { exp, mask };
}

function cookbookForbiddenResponse() {
  const html = `<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>Access Restricted | Daily Health Review</title><style>body{font-family:system-ui,sans-serif;background:#FBF7EF;color:#1A241E;margin:0;display:grid;place-items:center;min-height:100vh;padding:24px}.box{max-width:520px;background:#fff;border:1px solid rgba(26,36,30,.14);border-radius:18px;padding:32px;text-align:center}a.btn{display:inline-block;margin-top:16px;background:#1F4D35;color:#fff;padding:12px 22px;border-radius:999px;text-decoration:none;font-weight:600}</style></head><body><div class="box"><h1>403 &mdash; Member Access Required</h1><p>This download area is unlocked automatically right after Stripe checkout. If your browser session expired, email <strong>editorial@dailyhealthreviewus.com</strong> with your receipt email and we will restore access.</p><a class="btn" href="/cookbook/">View 500 Healthy Recipes Pack &rarr;</a></div></body></html>`;
  return new Response(html, {
    status: 403,
    headers: { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store', 'X-Robots-Tag': 'noindex, nofollow' }
  });
}

async function serveCookbookFreePdf(env) {
  if (!env || !env.DHR_FILES) return new Response('Storage not bound', { status: 503 });
  const obj = await env.DHR_FILES.get('free-10-quick-recipes.pdf');
  if (!obj) return new Response('File not found', { status: 404 });
  return new Response(obj.body, {
    status: 200,
    headers: {
      'Content-Type': 'application/pdf',
      'Content-Length': String(obj.size),
      'Content-Disposition': 'inline; filename="10_Quick_Recipes_Under_25_Min.pdf"',
      'Cache-Control': 'public, max-age=3600',
      'X-Robots-Tag': 'noindex, nofollow'
    }
  });
}

async function handleCookbookAccessStatus(request, env) {
  const cookies = parseCookbookCookies(request.headers.get('Cookie'));
  const parsed = await verifyCookbookToken(env && env.DHR_DELIVERY_SECRET, cookies[COOKBOOK_COOKIE_NAME]);
  if (!parsed) {
    return new Response(JSON.stringify({ main: false, bump: false, upsell: false, downsell: false }), {
      status: 403,
      headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store', 'X-Robots-Tag': 'noindex, nofollow' }
    });
  }
  return new Response(JSON.stringify({
    main: Boolean(parsed.mask & 1),
    bump: Boolean(parsed.mask & 2),
    upsell: Boolean(parsed.mask & 4),
    downsell: Boolean(parsed.mask & 8)
  }), {
    status: 200,
    headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store', 'X-Robots-Tag': 'noindex, nofollow' }
  });
}

async function fetchStripeSessionMask(env, sessionId) {
  if (!env || !env.STRIPE_LIVE_KEY || !sessionId || !sessionId.startsWith('cs_')) return 0;
  try {
    const res = await fetch(
      `https://api.stripe.com/v1/checkout/sessions/${encodeURIComponent(sessionId)}?expand[]=line_items.data.price.product`,
      { headers: { Authorization: `Bearer ${env.STRIPE_LIVE_KEY}` } }
    );
    if (!res.ok) return 0;
    const data = await res.json();
    if (data.payment_status !== 'paid') return 0;
    let mask = 0;
    const items = (data.line_items && data.line_items.data) || [];
    for (const item of items) {
      const prod = item && item.price ? item.price.product : null;
      const prodId = typeof prod === 'string' ? prod : (prod && prod.id) || '';
      if (prodId === COOKBOOK_MAIN_PROD) mask |= 1;
      if (prodId === COOKBOOK_BUMP_PROD) mask |= 2;
      if (prodId === COOKBOOK_UPSELL_PROD) mask |= 4;
      if (prodId === COOKBOOK_DOWNSELL_PROD) mask |= 8;
    }
    return mask;
  } catch {
    return 0;
  }
}

async function handleCookbookThankYou(context, url) {
  const { request, env } = context;
  const cookies = parseCookbookCookies(request.headers.get('Cookie'));
  const existing = await verifyCookbookToken(env && env.DHR_DELIVERY_SECRET, cookies[COOKBOOK_COOKIE_NAME]);
  const existingMask = existing ? existing.mask : 0;

  const sessionId = url.searchParams.get('session_id') || '';
  const stripeMask = sessionId ? await fetchStripeSessionMask(env, sessionId) : 0;
  const finalMask = existingMask | stripeMask;

  if (finalMask <= 0) {
    return cookbookForbiddenResponse();
  }

  const staticRes = await context.next();
  const headers = new Headers(staticRes.headers);
  headers.set('Cache-Control', 'private, no-store');
  headers.set('X-Robots-Tag', 'noindex, nofollow');

  if (stripeMask > 0 && env && env.DHR_DELIVERY_SECRET) {
    const exp = Math.floor(Date.now() / 1000) + 2592000; // 30 days
    const token = await signCookbookToken(env.DHR_DELIVERY_SECRET, exp, finalMask);
    headers.append(
      'Set-Cookie',
      `${COOKBOOK_COOKIE_NAME}=${encodeURIComponent(token)}; Path=/cookbook; HttpOnly; Secure; SameSite=Lax; Max-Age=2592000`
    );
  }

  return new Response(staticRes.body, { status: staticRes.status, headers });
}

async function handleCookbookProtectedFile(request, env, slug) {
  const entry = COOKBOOK_FILES[slug];
  if (!entry) return new Response('Not found', { status: 404 });

  const cookies = parseCookbookCookies(request.headers.get('Cookie'));
  const parsed = await verifyCookbookToken(env && env.DHR_DELIVERY_SECRET, cookies[COOKBOOK_COOKIE_NAME]);
  if (!parsed || (parsed.mask & entry.mask) !== entry.mask) {
    return cookbookForbiddenResponse();
  }

  if (!env || !env.DHR_FILES) return new Response('Storage not bound', { status: 503 });
  const obj = await env.DHR_FILES.get(entry.key);
  if (!obj) return new Response('File not found', { status: 404 });

  return new Response(obj.body, {
    status: 200,
    headers: {
      'Content-Type': 'application/pdf',
      'Content-Length': String(obj.size),
      'Content-Disposition': `attachment; filename="${entry.filename}"`,
      'Cache-Control': 'private, no-store',
      'X-Robots-Tag': 'noindex, nofollow'
    }
  });
}

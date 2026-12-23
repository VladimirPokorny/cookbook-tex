// Slovník pro skloňování počítaných slov.
// 'rod | jednotné číslo (1., 2., 3., 4., 6., 7. pád) | množné číslo (stejné pády)'
// Rod: m = mužský, f = ženský, n = střední. Víceslovná spojení jsou v pořádku.
(function (root) {
  root.SLOVNIK = `
m | gram, gramu, gramu, gram, gramu, gramem | gramy, gramů, gramům, gramy, gramech, gramy
m | kilogram, kilogramu, kilogramu, kilogram, kilogramu, kilogramem | kilogramy, kilogramů, kilogramům, kilogramy, kilogramech, kilogramy
m | mililitr, mililitru, mililitru, mililitr, mililitru, mililitrem | mililitry, mililitrů, mililitrům, mililitry, mililitrech, mililitry
m | litr, litru, litru, litr, litru, litrem | litry, litrů, litrům, litry, litrech, litry
f | lžíce, lžíce, lžíci, lžíci, lžíci, lžící | lžíce, lžic, lžícím, lžíce, lžících, lžícemi
f | lžička, lžičky, lžičce, lžičku, lžičce, lžičkou | lžičky, lžiček, lžičkám, lžičky, lžičkách, lžičkami
f | špetka, špetky, špetce, špetku, špetce, špetkou | špetky, špetek, špetkám, špetky, špetkách, špetkami
f | hrst, hrsti, hrsti, hrst, hrsti, hrstí | hrsti, hrstí, hrstem, hrsti, hrstech, hrstmi
m | hrnek, hrnku, hrnku, hrnek, hrnku, hrnkem | hrnky, hrnků, hrnkům, hrnky, hrncích, hrnky
m | stroužek, stroužku, stroužku, stroužek, stroužku, stroužkem | stroužky, stroužků, stroužkům, stroužky, stroužcích, stroužky
f | kulička, kuličky, kuličce, kuličku, kuličce, kuličkou | kuličky, kuliček, kuličkám, kuličky, kuličkách, kuličkami
m | plátek, plátku, plátku, plátek, plátku, plátkem | plátky, plátků, plátkům, plátky, plátcích, plátky
f | dávka, dávky, dávce, dávku, dávce, dávkou | dávky, dávek, dávkám, dávky, dávkách, dávkami
m | balíček, balíčku, balíčku, balíček, balíčku, balíčkem | balíčky, balíčků, balíčkům, balíčky, balíčcích, balíčky
n | vejce, vejce, vejci, vejce, vejci, vejcem | vejce, vajec, vejcím, vejce, vejcích, vejci
n | celé vejce, celého vejce, celému vejci, celé vejce, celém vejci, celým vejcem | celá vejce, celých vajec, celým vejcím, celá vejce, celých vejcích, celými vejci
m | žloutek, žloutku, žloutku, žloutek, žloutku, žloutkem | žloutky, žloutků, žloutkům, žloutky, žloutcích, žloutky
m | bílek, bílku, bílku, bílek, bílku, bílkem | bílky, bílků, bílkům, bílky, bílcích, bílky
m | vanilkový cukr, vanilkového cukru, vanilkovému cukru, vanilkový cukr, vanilkovém cukru, vanilkovým cukrem | vanilkové cukry, vanilkových cukrů, vanilkovým cukrům, vanilkové cukry, vanilkových cukrech, vanilkovými cukry
m | bobkový list, bobkového listu, bobkovému listu, bobkový list, bobkovém listu, bobkovým listem | bobkové listy, bobkových listů, bobkovým listům, bobkové listy, bobkových listech, bobkovými listy
f | cibule, cibule, cibuli, cibuli, cibuli, cibulí | cibule, cibulí, cibulím, cibule, cibulích, cibulemi
f | mrkev, mrkve, mrkvi, mrkev, mrkvi, mrkví | mrkve, mrkví, mrkvím, mrkve, mrkvích, mrkvemi
f | petržel, petržele, petrželi, petržel, petrželi, petrželí | petržele, petrželí, petrželím, petržele, petrželích, petrželemi
m | celer, celeru, celeru, celer, celeru, celerem | celery, celerů, celerům, celery, celerech, celery
m | středně velký celer, středně velkého celeru, středně velkému celeru, středně velký celer, středně velkém celeru, středně velkým celerem | středně velké celery, středně velkých celerů, středně velkým celerům, středně velké celery, středně velkých celerech, středně velkými celery
m | řapík, řapíku, řapíku, řapík, řapíku, řapíkem | řapíky, řapíků, řapíkům, řapíky, řapících, řapíky
m | citron, citronu, citronu, citron, citronu, citronem | citrony, citronů, citronům, citrony, citronech, citrony
n | jablko, jablka, jablku, jablko, jablku, jablkem | jablka, jablek, jablkům, jablka, jablkách, jablky
f | brambora, brambory, bramboře, bramboru, bramboře, bramborou | brambory, brambor, bramborám, brambory, bramborách, bramborami
n | rajče, rajčete, rajčeti, rajče, rajčeti, rajčetem | rajčata, rajčat, rajčatům, rajčata, rajčatech, rajčaty
f | paprika, papriky, paprice, papriku, paprice, paprikou | papriky, paprik, paprikám, papriky, paprikách, paprikami
m | plech, plechu, plechu, plech, plechu, plechem | plechy, plechů, plechům, plechy, pleších, plechy
m | kus, kusu, kusu, kus, kusu, kusem | kusy, kusů, kusům, kusy, kusech, kusy
m | slepený kus, slepeného kusu, slepenému kusu, slepený kus, slepeném kusu, slepeným kusem | slepené kusy, slepených kusů, slepeným kusům, slepené kusy, slepených kusech, slepenými kusy
f | velká vánočka, velké vánočky, velké vánočce, velkou vánočku, velké vánočce, velkou vánočkou | velké vánočky, velkých vánoček, velkým vánočkám, velké vánočky, velkých vánočkách, velkými vánočkami
`.trim().split('\n').map(l => {
    const [rod, sg, pl] = l.split('|').map(x => x.trim());
    return { rod, sg: sg.split(/,\s*/), pl: pl.split(/,\s*/) };
  });
})(typeof window !== 'undefined' ? window : globalThis);

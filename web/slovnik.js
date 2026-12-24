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
f | porce, porce, porci, porci, porci, porcí | porce, porcí, porcím, porce, porcích, porcemi
f | kyselá okurka, kyselé okurky, kyselé okurce, kyselou okurku, kyselé okurce, kyselou okurkou | kyselé okurky, kyselých okurek, kyselým okurkám, kyselé okurky, kyselých okurkách, kyselými okurkami
f | salátová okurka, salátové okurky, salátové okurce, salátovou okurku, salátové okurce, salátovou okurkou | salátové okurky, salátových okurek, salátovým okurkám, salátové okurky, salátových okurkách, salátovými okurkami
m | rohlík, rohlíku, rohlíku, rohlík, rohlíku, rohlíkem | rohlíky, rohlíků, rohlíkům, rohlíky, rohlících, rohlíky
f | houska, housky, housce, housku, housce, houskou | housky, housek, houskám, housky, houskách, houskami
m | krajíc, krajíce, krajíci, krajíc, krajíci, krajícem | krajíce, krajíců, krajícům, krajíce, krajících, krajíci
m | kulatý piškot, kulatého piškotu, kulatému piškotu, kulatý piškot, kulatém piškotu, kulatým piškotem | kulaté piškoty, kulatých piškotů, kulatým piškotům, kulaté piškoty, kulatých piškotech, kulatými piškoty
m | svazek, svazku, svazku, svazek, svazku, svazkem | svazky, svazků, svazkům, svazky, svazcích, svazky
m | hřebíček, hřebíčku, hřebíčku, hřebíček, hřebíčku, hřebíčkem | hřebíčky, hřebíčků, hřebíčkům, hřebíčky, hřebíčcích, hřebíčky
n | kuřecí stehno, kuřecího stehna, kuřecímu stehnu, kuřecí stehno, kuřecím stehnu, kuřecím stehnem | kuřecí stehna, kuřecích stehen, kuřecím stehnům, kuřecí stehna, kuřecích stehnech, kuřecími stehny
f | švestka, švestky, švestce, švestku, švestce, švestkou | švestky, švestek, švestkám, švestky, švestkách, švestkami
m | knedlík, knedlíku, knedlíku, knedlík, knedlíku, knedlíkem | knedlíky, knedlíků, knedlíkům, knedlíky, knedlících, knedlíky
m | závin, závinu, závinu, závin, závinu, závinem | záviny, závinů, závinům, záviny, závinech, záviny
f | bábovka, bábovky, bábovce, bábovku, bábovce, bábovkou | bábovky, bábovek, bábovkám, bábovky, bábovkách, bábovkami
n | kuře, kuřete, kuřeti, kuře, kuřeti, kuřetem | kuřata, kuřat, kuřatům, kuřata, kuřatech, kuřaty
f | kachna, kachny, kachně, kachnu, kachně, kachnou | kachny, kachen, kachnám, kachny, kachnách, kachnami
f | pizza, pizzy, pizze, pizzu, pizze, pizzou | pizzy, pizz, pizzám, pizzy, pizzách, pizzami
f | půlka, půlky, půlce, půlku, půlce, půlkou | půlky, půlek, půlkám, půlky, půlkách, půlkami
m | květák, květáku, květáku, květák, květáku, květákem | květáky, květáků, květákům, květáky, květácích, květáky
f | limetka, limetky, limetce, limetku, limetce, limetkou | limetky, limetek, limetkám, limetky, limetkách, limetkami
f | jarní cibulka, jarní cibulky, jarní cibulce, jarní cibulku, jarní cibulce, jarní cibulkou | jarní cibulky, jarních cibulek, jarním cibulkám, jarní cibulky, jarních cibulkách, jarními cibulkami
f | červená cibule, červené cibule, červené cibuli, červenou cibuli, červené cibuli, červenou cibulí | červené cibule, červených cibulí, červeným cibulím, červené cibule, červených cibulích, červenými cibulemi
m | koláč, koláče, koláči, koláč, koláči, koláčem | koláče, koláčů, koláčům, koláče, koláčích, koláči
m | bochník, bochníku, bochníku, bochník, bochníku, bochníkem | bochníky, bochníků, bochníkům, bochníky, bochnících, bochníky
m | medovník, medovníku, medovníku, medovník, medovníku, medovníkem | medovníky, medovníků, medovníkům, medovníky, medovnících, medovníky
n | rozšlehané vejce, rozšlehaného vejce, rozšlehanému vejci, rozšlehané vejce, rozšlehaném vejci, rozšlehaným vejcem | rozšlehaná vejce, rozšlehaných vajec, rozšlehaným vejcím, rozšlehaná vejce, rozšlehaných vejcích, rozšlehanými vejci
f | cuketa, cukety, cuketě, cuketu, cuketě, cuketou | cukety, cuket, cuketám, cukety, cuketách, cuketami
m | lilek, lilku, lilku, lilek, lilku, lilkem | lilky, lilků, lilkům, lilky, lilcích, lilky
m | vanilkový lusk, vanilkového lusku, vanilkovému lusku, vanilkový lusk, vanilkovém lusku, vanilkovým luskem | vanilkové lusky, vanilkových lusků, vanilkovým luskům, vanilkové lusky, vanilkových luscích, vanilkovými lusky
f | hvězdička, hvězdičky, hvězdičce, hvězdičku, hvězdičce, hvězdičkou | hvězdičky, hvězdiček, hvězdičkám, hvězdičky, hvězdičkách, hvězdičkami
m | svitek, svitku, svitku, svitek, svitku, svitkem | svitky, svitků, svitkům, svitky, svitcích, svitky
f | šalotka, šalotky, šalotce, šalotku, šalotce, šalotkou | šalotky, šalotek, šalotkám, šalotky, šalotkách, šalotkami
f | chilli paprička, chilli papričky, chilli papričce, chilli papričku, chilli papričce, chilli papričkou | chilli papričky, chilli papriček, chilli papričkám, chilli papričky, chilli papričkách, chilli papričkami
m | stonek, stonku, stonku, stonek, stonku, stonkem | stonky, stonků, stonkům, stonky, stoncích, stonky
m | rýžový papír, rýžového papíru, rýžovému papíru, rýžový papír, rýžovém papíru, rýžovým papírem | rýžové papíry, rýžových papírů, rýžovým papírům, rýžové papíry, rýžových papírech, rýžovými papíry
f | kreveta, krevety, krevetě, krevetu, krevetě, krevetou | krevety, krevet, krevetám, krevety, krevetách, krevetami
f | oloupaná kreveta, oloupané krevety, oloupané krevetě, oloupanou krevetu, oloupané krevetě, oloupanou krevetou | oloupané krevety, oloupaných krevet, oloupaným krevetám, oloupané krevety, oloupaných krevetách, oloupanými krevetami
f | bagetka, bagetky, bagetce, bagetku, bagetce, bagetkou | bagetky, bagetek, bagetkám, bagetky, bagetkách, bagetkami
f | nakrájená jarní cibulka, nakrájené jarní cibulky, nakrájené jarní cibulce, nakrájenou jarní cibulku, nakrájené jarní cibulce, nakrájenou jarní cibulkou | nakrájené jarní cibulky, nakrájených jarních cibulek, nakrájeným jarním cibulkám, nakrájené jarní cibulky, nakrájených jarních cibulkách, nakrájenými jarními cibulkami
f | bageta, bagety, bagetě, bagetu, bagetě, bagetou | bagety, baget, bagetám, bagety, bagetách, bagetami
f | štola, štoly, štole, štolu, štole, štolou | štoly, štol, štolám, štoly, štolách, štolami
f | tortilla, tortilly, tortille, tortillu, tortille, tortillou | tortilly, tortill, tortillám, tortilly, tortillách, tortillami
n | avokádo, avokáda, avokádu, avokádo, avokádu, avokádem | avokáda, avokád, avokádům, avokáda, avokádech, avokády
f | špejle, špejle, špejli, špejli, špejli, špejlí | špejle, špejlí, špejlím, špejle, špejlích, špejlemi
m | filet, filetu, filetu, filet, filetu, filetem | filety, filetů, filetům, filety, filetech, filety
m | pomeranč, pomeranče, pomeranči, pomeranč, pomeranči, pomerančem | pomeranče, pomerančů, pomerančům, pomeranče, pomerančích, pomeranči
`.trim().split('\n').map(l => {
    const [rod, sg, pl] = l.split('|').map(x => x.trim());
    return { rod, sg: sg.split(/,\s*/), pl: pl.split(/,\s*/) };
  });
})(typeof window !== 'undefined' ? window : globalThis);

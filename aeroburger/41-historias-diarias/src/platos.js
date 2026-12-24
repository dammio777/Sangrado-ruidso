/* Un renglón por historia. Textos y precios exactos de 38-carta-digital/src/datos.json; combo = papas a la francesa + gaseosa.
   Sin foto propia todavía: Learjet 45, Dromader y Sánduche de res. No se les pone la foto de otro plato. */

/* PLANOS */
plano('airbus','Airbus 380','airbus',690,905,0,[['Cheddar',760,520,640,761],['El pan',74,540,388,853],['200 g de carne',716,706,720,940],['Tocineta',770,1226,600,1060],['Otros 200 g',74,1204,322,1015]],['Carne','400 g','2 de 200 g'],45000,50000);
plano('atr','ATR 45','atr',720,915,0,[['El pan','a',.34,.3],['Tocineta','b',.94,.5],['Lechuga','c2',.09,.82],['180 g de cerdo','c',.36,.72],['Cebolla','d',.86,.77]],['Carne','180 g','De cerdo'],27000,30000,{al:.889});
plano('f16','F 16','f16',760,915,0,[['El pan','a',.4,.2],['Tocineta','b',.95,.455],['Extra picante','c',.45,.55],['Lechuga','c2',.27,.745],['Cebolla','d',.79,.76]],['Carne','200 g','Res, extra picante'],32000,35000,{al:.803});
plano('cta','CTA','cta',770,925,0,[['El pan','a',.4,.2],['Tocineta',72,640,385,912],['200 g de res','c',.4,.68],['Lechuga','d',.82,.71]],['Carne','200 g','De res'],32000,35000,{al:.913,x:695});
plano('pilatus','Pilatus','pilatus',770,905,0,[['El pan','a2',.42,.42],['Cheddar','b2',.7,.6],['Tocineta','d',.5,.66],['Arándanos<br>envinados','c2',.19,.57]],['Carne','200 g','Con arándanos'],34000,37000,{al:.914});
plano('boeing','Boeing 737','boeing',810,905,0,[['El pan','a',.42,.16],['Tocineta',72,668,216,862],['Cheddar','b',.56,.33],['Trozos de chicharrón','c',.2,.63],['Lechuga','d',.9,.62]],['Carne','200 g','Con chicharrón'],35000,38000,{al:.6456});
plano('legacy','Legacy','legacy',780,905,0,[['El pan','a',.42,.18],['Tajada de maduro','b',.55,.43],['Cheddar','b2',.74,.62],['100 % punta de anca','c',.3,.74],['Lechuga','d',.6,.9]],['Carne','200 g','Punta de anca'],42000,45000,{al:.73});

/* AMARILLAS: solo hamburguesas */
amarillo('airbus','Airbus 380','DOBLE','CARNE','airbus',850,45000);
amarillo('atr','ATR 45','180 G','DE CERDO','atr',840,27000,{px:750,py:590});
amarillo('f16','F 16','EXTRA','PICANTE','f16',920,32000,{px:752,py:560});
amarillo('cta','CTA','200 G','DE RES','cta',850,32000,{dx:115,y:868,r:0,px:36,py:640});
amarillo('pilatus','Pilatus','ARÁNDANOS','ENVINADOS','pilatus',930,34000,{px:752,py:560});
amarillo('boeing','Boeing 737','TIENE','CHICHARRÓN','boeing',1040,35000,{px:762,py:530});
amarillo('legacy','Legacy','PUNTA','DE ANCA','legacy',960,42000,{px:752,py:560});

/* AZULES: solo lo que va en combo */
azul('airbus','LA AIRBUS 380','EN COMBO',[['papas',290,1030,430,-6],['airbus2',650,1095,780,-4]],50000);
azul('atr','LA ATR 45','EN COMBO',[['papas',285,1035,430,-6],['atr',680,1085,720,0]],30000);
azul('f16','LA F 16','EN COMBO',[['papas',285,1035,430,-6],['f16',670,1085,780,-3]],35000);
azul('cta','LA CTA','EN COMBO',[['papas',270,1035,430,-6],['cta',710,1070,740,0]],35000);
azul('pilatus','LA PILATUS','EN COMBO',[['pilatus_combo',555,1055,880,0]],37000);
azul('boeing','LA BOEING 737','EN COMBO',[['papas',285,1035,430,-6],['boeing',645,1120,830,-3]],38000);
azul('legacy','LA LEGACY','EN COMBO',[['papas',285,1035,430,-6],['legacy',650,1090,820,-3]],45000);
azul('general','PÍDELA','EN COMBO',[['combo',540,1065,920,-3]],30000,{desde:1});
azul('todas','TODAS SALEN','EN COMBO',[['combo2',540,1050,1030,0]],30000,{desde:1});
azul('aerosanduche','AEROSÁNDUCHE','EN COMBO',[['aerosanduche',540,1040,1040,-3]],0,{abajo:'PÍDELO ASÍ'});
azul('sanduche_pollo','EL DE POLLO','EN COMBO',[['aerosand',680,1078,720,0]],0,{abajo:'PÍDELO ASÍ'});

/* VERDES: todos los platos */
verde('torre','Torre de<br>Control','torre',930,960,'Papas de la casa, queso, salchicha, carne de res, guacamole y tocineta.',[['Personal',27000],['Grande',40000]]);
verde('hercules','Hércules','hercules',990,890,'Papas de la casa con queso rallado, salchicha, tocineta y aero salsa.',[['Personal',24000],['Grande',34000]],{f:200,sy:1225});
verde('gavilan','Gavilán','gavilan',960,900,'Papas caseras, maicitos, platanitos maduros, pollo desmechado y salchicha ranchera.',[['Grande',42000]],{f:220});
verde('sanduche_pollo','Sánduche<br>de pollo','aerosand',730,968,'Pollo desmechado con salsa queso parmesano, en una cama de lechuga.',[['Personal',24000],['Grande',28000]],{som:0});
verde('choripan','Choripán','choripan',1010,900,'Chorizo doradito al punto, pan tierno y salsas caseras.',[['',25000]],{f:210,x:505,som:0});
verde('punta','Punta de anca','p_punta',1250,1110,'Con papas crujientes y ensalada fresca.',[['',40000]],{f:140,x:455,bajo:1});
verde('costillas','Costillas<br>BBQ','p_costillas',1180,1035,'Costillas tiernas, bañadas en nuestra salsa BBQ casera.',[['',44000]],{bajo:1});
verde('empanadas','Cuatro<br>empanadas','p_empanadas',1120,1030,'Semi hojaldradas, de pollo o carne.',[['Las 4',14000]],{bajo:1});
verde('jugos','Jugos','jugos',690,900,'En agua o en leche, para acompañar lo que vayas a pedir.',[['En agua',9000],['En leche',10000]],{f:220,sy:1255});
verde('soda','Soda<br>saborizada','soda',575,985,'Fría y con toques frutales, para acompañar tu hamburguesa.',[['',10000]],{bajo:1});
verde('canelazo','Canelazo','canelazo',700,935,'Una bebida caliente para las tardes frías de Santa Elena.',[['Canelazo',15000],['Vino caliente',22000]],{f:200,bajo:1});

/* FICHAS con emojis */
ficha('torre','Torre de Control','1f5fc','f_torre',720,720,[[['Papas',PAP],['Queso',CHE],['Tocineta',TOC]],[['Carne de res',CAR],['Salchicha',PER]],[['Guacamole',AGU],['Tomate',TOM]]],[AGU,PAP,PER,CHE],'Personal $27.000 · Grande $40.000');
ficha('hercules','Hércules','1f4aa','f_herc2',740,740,[[['Papas',PAP],['Queso rallado',CHE]],[['Salchicha',PER],['Tocineta',TOC]],[['Aero salsa',SAL]]],[PAP,TOC,PER,CHE],'Personal $24.000 · Grande $34.000');
ficha('gavilan','Gavilán','1f985','f_gavilan',720,740,[[['Maicitos',MAI],['Pollo desmechado',POL]],[['Plátano maduro',PLA],['Papas',PAP]],[['Salchicha ranchera',PER]]],[MAI,POL,PLA,PER],'Grande $42.000');
ficha('sanduche_pollo','Sánduche de pollo',SAN,'f_sanduche',720,780,[[['Pollo desmechado',POL],['Lechuga',LEC]],[['Salsa queso parmesano',CHE]]],[SAN,PAP,CHE,LEC],'Personal $24.000 · Grande $28.000',{baja:40});
ficha('choripan','Choripán',PER,'f_choripan',800,780,[[['Chorizo',PER],['Pan tierno',PAN]],[['Salsas caseras',SAL]]],[PER,PAP,PAN,LEC],'$25.000',{baja:40});
ficha('punta','Punta de anca',CAR,'f_punta',850,620,[[['Papas crujientes',PAP]],[['Ensalada fresca',ENS]]],[CAR,PAP,ENS,TOM],'$40.000',{baja:120});
ficha('costillas','Costillas BBQ',COS,'f_costillas',850,620,[[['Bien tiernas',COS]],[['Salsa BBQ casera',SAL]]],[COS,PAP,SAL,ENS],'$44.000',{baja:120});
ficha('empanadas','Empanadas x 4',EMP,'f_empanadas',850,560,[[['Pollo',POL],['Carne',CAR]],[['Semi hojaldradas',EMP]]],[EMP,POL,CAR,'2615'],'$14.000',{baja:140});
ficha('jugos','Jugos de la casa','1f9c3','f_jugos',700,820,[[['En agua','1f4a7'],['En leche','1f964']]],['1f9c3','1f964','1f9ca',BUR],'En agua $9.000 · En leche $10.000',{baja:70});
ficha('airbus','Airbus 380','2708-fe0f','f_airbus2',720,740,[[['Doble carne',CAR],['Cheddar',CHE]],[['Tocineta',TOC],['Lechuga',LEC],['Tomate',TOM]],[['Cebolla',CEB],['Salsa de ajo',AJO]]],[BUR,CHE,TOC,LEC],'Sola $45.000 · En combo $50.000',{pos:'35% 50%',zoom:'115%'});
ficha('atr','ATR 45','2708-fe0f','f_atr',720,740,[[['180 g de cerdo',CER],['Cheddar',CHE]],[['Tocineta',TOC],['Lechuga',LEC],['Tomate',TOM]],[['Cebolla',CEB],['Salsa de ajo',AJO]]],[BUR,CHE,TOC,LEC],'Sola $27.000 · En combo $30.000');
ficha('cta','CTA','2708-fe0f','f_cta',740,740,[[['200 g de res',CAR],['Cheddar',CHE]],[['Tocineta',TOC],['Lechuga',LEC],['Tomate',TOM]],[['Cebolla',CEB],['Salsa de ajo',AJO]]],[BUR,CHE,TOC,LEC],'Sola $32.000 · En combo $35.000');
ficha('pilatus','Pilatus','2708-fe0f','f_pilatus',860,700,[[['200 g de res',CAR],['Arándanos envinados',ARA]],[['Cheddar',CHE],['Tocineta',TOC],['Lechuga',LEC]],[['Cebolla',CEB],['Salsa de ajo',AJO]]],[ARA,BUR,TOC,CHE],'Sola $34.000 · En combo $37.000');
ficha('legacy','Legacy','2708-fe0f','f_legacy2',740,740,[[['Punta de anca',CAR],['Maduro',PLA]],[['Cheddar',CHE],['Tocineta',TOC],['Lechuga',LEC]],[['Cebolla',CEB],['Salsa de ajo',AJO]]],[PLA,BUR,CHE,TOC],'Sola $42.000 · En combo $45.000');

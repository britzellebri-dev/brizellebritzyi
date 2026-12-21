// Códigos ISO 3166-1; los nombres salen traducidos de Intl.DisplayNames.
const CODES = 'AF AL DZ AD AO AG AR AM AU AT AZ BS BH BD BB BY BE BZ BJ BT BO BA BW BR BN BG BF BI CV KH CM CA CF TD CL CN CO KM CG CD CR CI HR CU CY CZ DK DJ DM DO EC EG SV GQ ER EE SZ ET FJ FI FR GA GM GE DE GH GR GD GT GN GW GY HT HN HK HU IS IN ID IR IQ IE IL IT JM JP JO KZ KE KI KW KG LA LV LB LS LR LY LI LT LU MO MG MW MY MV ML MT MH MR MU MX FM MD MC MN ME MA MZ MM NA NR NP NL NZ NI NE NG KP MK NO OM PK PW PS PA PG PY PE PH PL PT PR QA RO RU RW KN LC VC WS SM ST SA SN RS SC SL SG SK SI SB SO ZA KR SS ES LK SD SR SE CH SY TW TJ TZ TH TL TG TO TT TN TR TM TV UG UA AE GB US UY UZ VU VA VE VN YE ZM ZW'.split(' ');

export function countryName(code, lang) {
  if (!code) return '';
  try { return new Intl.DisplayNames([lang], { type: 'region' }).of(code) || code; } catch { return code; }
}
export function countryList(lang) {
  const coll = new Intl.Collator(lang);
  return CODES.map(c => ({ code: c, name: countryName(c, lang) })).sort((a, b) => coll.compare(a.name, b.name));
}
// Centro aproximado (lon, lat) para marcar países en el mapa con datos reales.
export const CENTROIDS = {
  AR:[-64,-34],AU:[134,-25],BR:[-52,-10],CA:[-100,58],CL:[-71,-33],CN:[104,35],CO:[-74,4],DE:[10,51],EG:[30,27],ES:[-4,40],
  FR:[2,46],GB:[-2,54],IN:[78,22],IT:[12.5,42.5],JP:[138,37],KE:[38,0],KR:[128,36],MA:[-6,32],MX:[-102,23],NG:[8,9],
  PE:[-75,-9],PH:[122,12],PT:[-8,39.5],RU:[90,60],SE:[16,62],SN:[-14.5,14.5],US:[-98,39],VE:[-66,7],ZA:[25,-29],ID:[118,-2],
  TR:[35,39],UY:[-56,-33],EC:[-78,-1.5],GT:[-90.3,15.5],CU:[-79,21.5],DO:[-70.5,19],PR:[-66.5,18.2],BO:[-64.5,-17],PY:[-58,-23],
  CR:[-84,10],PA:[-80,8.5],NL:[5.5,52.3],BE:[4.5,50.6],CH:[8.2,46.8],AT:[14.5,47.5],PL:[19,52],IE:[-8,53.2],GR:[22,39],
  NZ:[172,-41],TH:[101,15],VN:[106,16],UA:[31,49],NO:[9,61],DK:[10,56],FI:[26,63],TW:[121,23.7],SG:[103.8,1.35],AE:[54,24],
};

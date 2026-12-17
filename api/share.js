/* =========================================================
   シミュラボ 拡散カウンターAPI（Vercel Serverless Function 版）
   - GET  /api/share?sim=<id>   → { sim, count }      （現在値を返す）
   - POST /api/share  body:{sim} → { sim, count }      （+1して返す）

   ■ 使い方（公開時）
   1. Vercel にこのフォルダごとデプロイ
   2. Vercel KV（または Upstash Redis）をプロジェクトに追加
      → 環境変数 KV_REST_API_URL / KV_REST_API_TOKEN が自動で入る
   3. `npm i @vercel/kv` を依存に追加
   4. assets/share-counter.js の  const API = ''  を  '/api/share'  に変更
   これだけで「全ユーザー横断の本物のシェア数」になる。

   ■ 他社サービスの場合
   - Netlify Functions / Cloudflare Workers でも、KVに INCR するだけで同等。
   - 保存先キーは share:<sim> 。集計の中身は単純なカウンタ。
   ========================================================= */
import { kv } from '@vercel/kv';

// 受け付けるシミュID（不正キーでKVを汚さないためのホワイトリスト）
const ALLOW = new Set([
  'dollar-yen-chart', 'sekai-jisa', 'kyou-fukusou', 'kyou-no-tsuki', 'kin-souba', 'shukujitsu-calendar', 'kaigai-shukujitsu', 'kakutei-shinkoku-itsu', 'obon-itsu', 'kafun-yohou',
  'kaigi-cost', 'jutai', 'scroll-distance', 'machi-jikan',
  'catchcopy', 'influencer-soroban', 'kuchikomi-hakyu',
  'subsc', 'caffeine', 'sleep-debt', 'warikan', 'takarakuji',
  'oyako', 'infure', 'if-company', 'nidone', 'chiritsumo', 'shutten',
  'tenshoku', 'fire', 'kyuryobi', 'coffee-life', 'yoi', 'taiju',
  'unmei', 'mental-age', 'isekai', 'neage',
  'konkatsu-match', 'konkatsu-jouken', 'konkatsu-type',
  'kokuhaku', 'ryomoi', 'aisho-name', 'same-class', 'moteki',
  'life', 'forest-fire', 'schelling', 'sandpile', 'boids',
  'double-pendulum', 'wave', 'diffusion', 'turing', 'sync',
  'ad-roas', 'ltv', 'coupon', 'chirashi-web',
  'jutaku-loan', 'kuriage', 'hosho', 'rougo',
  'zangyo', 'yukyu', 'freelance', 'tsukin',
  'goukaku', 'benkyo-time', 'gakuhi', 'bukatsu',
  'bep', 'noshow', 'jinkenhi', 'nisa', 'kuruma-iji', 'furusato',
  'jikkou-jikyu', 'fukugyo-zei', 'shouyo-tedori', 'tango', 'shogakukin', 'benkyo-target',
  'kaiten', 'line-cv', 'zaiko', 'chochiku-mokuhyo', 'reborisk', 'fukuri72',
  'taishokukin', 'nenkin-mikomi', 'zaitaku-setsuyaku', 'naishin', 'juken-hiyou', 'natsuyasumi',
  'kosodate-hiyou', 'kodomo-jikan', 'ikukyu', 'jidou-teate', 'hoiku-youchi', 'omutsu', 'shinchou', 'nezukashi', 'gakushi', 'okozukai', 'pet-age', 'pet-hiyou', 'pet-jikan', 'pet-hoken', 'sanpo', 'neko-nemuri', 'food-ryou', 'tatou', 'pet-taiju', 'pet-gohan-life',
  'buzz', 'kakaku-matsu', 'naming-buzz', 'gacha', 'kakuyasu-sim', 'jihanki', 'kinenbi', 'enkyori', 'aishou-seiza',
  'seo-ctr', 'seo-kachi', 'zero-click', 'ai-inyou', 'repeat-rieki',
  'bmi', 'kiso-taisha', 'tainai-nenrei', 'suibun', 'taishibo', 'hosu-karori', 'sake-karori', 'suimin-cycle', 'suwari', 'mizu-body',
  'tanjyobi-uranai', 'zensei', 'kotoshi-unsei', 'namae-uranai', 'soul-color', 'doubutsu-uranai', 'ketsueki-aishou', 'lucky-today', 'kyusei', 'tarot-today',
  'nenpi-gas', 'ev-vs-gas', 'kuruma-yosan', 'kousoku-shita', 'shaken-tsumitate', 'souko-kyori', 'chuko-nedan', 'drive-yosan', 'tsukin-car', 'kuruma-hoyuu',
  'ryohi', 'mile-tamaru', 'jisa-boke', 'kaigai-iju', 'tabi-tsumitate', 'lcc-shinkansen', 'gasolin-doko', 'onsen-seiha', 'sekai-isshu', 'theme-park',
  'yachin-tekisei', 'hikkoshi-hiyou', 'chintai-mochiie', 'denki-setsuyaku', 'hitorigurashi', 'kounetsu', 'net-hikari', 'kaji-jikan', 'kagu-tsumitate', 'tatami-henkan',
  'ramen-roudou', 'gaishoku-jisui', 'issho-tabemono', 'conveni-super', 'karori-undou', 'cafe-nenkan', 'obento-lunch', 'tabehoudai', 'uber-jisui', 'nomikai-nenkan',
  'lorenz', 'pendulum-wave', 'solar-system', 'gravity', 'fireworks', 'fractal-tree', 'mandelbrot', 'starfield', 'gears', 'dna', 'reaction-test', 'typing-test', 'memory-test', 'spirograph', 'ripple',
  'datsumo-sougaku', 'cosme-nenkan', 'fuku-shogai', 'biyoin-nenkan', 'diet-mokuhyou', 'nail-matsu', 'hada-nenrei', 'wardrobe', 'kami-nobiru', 'depacos',
  'marathon-yosoku', 'run-pace', 'kintore-1rm', 'tairyoku-nenrei', 'shomou-undou', 'golf-handi', 'swim-pace', 'jitensha', 'taishibo-otoshi', 'shinpaku-zone',
  'oshi-nenkan', 'live-ensei', 'subsc-motodori', 'tsumige', 'eiga-shougai', 'manga-otomegai', 'oshi-jikan', 'ticket-tousen', 'live-sankai', 'goods-shuunou',
  'stress-do', 'seikaku-type', 'moeotsuki-do', 'jiko-koutei', 'komyu-type', 'kachikan', 'chrono', 'ketsudan', 'resilience', 'kokoro-yoyuu',
  'point-katsu', 'atm-tesuuryo', 'tsumitate-fukuri', 'jinsei-calendar', 'seimei-suimin', 'sumaho-shogai', 'cvr-uriage', 'follower-kachi', 'email-cv', 'deto-yosan', 'kekkonshiki-hiyou', 'birthday-aishou', 'genka-rieki', 'kyakutanka-up', 'kaiin-monthly', 'ideco-setsuzei', 'haitou-shisan', 'souzoku-zei', 'nenshu-tedori', 'shoushin-sa', 'fukugyo-mokuhyou', 'juku-sougaku', 'gakureki-chingin', 'pomodoro', 'nyuuji-hiyou', 'kodomo-shokuhi', 'narai-goto', 'pet-iryou', 'pet-toilet', 'pet-trim', 'tabako-cost', 'kakuzato', 'kaidan', 'birthstone', 'yesno-uranai', 'biorhythm', 'kuruma-shogai', 'jidousha-zei', 'taiya-cost', 'shogai-ryokou', 'gaika-ryougae', 'camp-hiyou', 'koushinryo', 'kaden-denkidai', 'mizu-setsuyaku', 'shokuhi-tekisei', 'osake-shogai', 'okashi-nenkan', 'kutsu-shogai', 'gym-motodori', 'supple-nenkan', 'yakyu-kyusoku', 'vertical-jump', 'undou-shukan', 'oshi-anniv', 'cosplay-hiyou', 'hakooshi', 'motivation-type', 'kansha-do', 'shuuchu-type', 'galton', 'lissajous', 'magnet', 'kaleido', 'aim-trainer', 'color-test',
  'seiseki-hyotei', 'test-toukei', 'naishin-keisan', 'shoken-jitan', 'saiten-jikan', 'sekigae-pattern', 'class-kumiawase', 'han-wake', 'shusseki-ritsu', 'print-cost', 'wasure-kyokusen', 'hensachi', 'zangyo-kyoin', 'tairyoku-hyouka', 'kyushoku-shukin',
  'hyoutei-heikin', 'gpa', 'jugyou-jisuu', 'kekka-tani', 'kyoin-kyuryo', 'kyosai-bairitsu', 'gakkyu-hensei',
  'shukatsu-sougaku', 'ohaka-hiyou', 'sougi-hiyou', 'kaigo-hiyou', 'nenkin-kurisage', 'seizen-zoyo', 'kougaku-ryoyo', 'ending-do', 'kenkou-jumyo', 'isan-bunkatsu',
  'juuminzei', 'shotokuzei', 'iryouhi-koujo', 'nenmatsu-chousei', 'fuyou-koujo', 'kabu-zei', 'shouhizei', 'kojin-jigyo', 'zoyozei', 'taishokukin-zei',
  'heigan-goukaku', 'hitsuyo-hensachi', 'juken-sougaku', 'juken-jikan', 'chugaku-juken', 'moshi-hantei', 'goukaku-saiteiten', 'nyushi-shindan', 'yobikou-hiyou', 'shigan-bairitsu',
  'kotoshi-pct', 'otoshidama', 'bonus-haibun', 'christmas-yosan', 'nengajo-cost', 'kisei-hiyou', 'goshugi-souba', 'hanami-yosan', 'valentine-yosan', 'gyouji-countdown',
  'input-jitan', 'gijiroku-jitan', 'mail-jitan', 'blog-shippitsu', 'moji-okoshi', 'shorui-jitan', 'chat-jitan', 'memo-jitan', 'shogai-typing', 'kenshouen',
  'nenrei-keisan', 'shussan-yotei', 'waribiki',
  'snowflake', 'three-body', 'doppler', 'newtons-cradle', 'sort-visualizer', 'voronoi', 'flow-field', 'koch', 'montecarlo-pi', 'double-slit',
  'voice-memo', 'voice-diary', 'sotsuron-jitan', 'sumaho-input', 'ai-bunsho', 'writer-jikyu', 'dokusho-memo', 'input-baisoku', 'atama-tana', 'jinsei-input',
  'aisho-16type', 'doubutsu-type', 'pet-aisho-type', 'sengoku-busho', 'sangokushi-type', 'osake-type', 'iro-type', 'hana-type', 'yoji-jukugo-type', 'tenshoku-type',
  'percent-keisan', 'bunsuu-keisan', 'jikan-keisan', 'shinsu-henkan', 'wareki-henkan', 'nissu-keisan', 'kakuritsu-keisan', 'tani-henkan', 'hayasa-keisan', 'moji-count',
  'stress-check', 'hsp-shindan', 'edo-umare', 'tsukaimichi-test', 'matsu-chikara', 'zukei-housoku', 'matomekata-test', 'iq-yottsu-chikara', 'akubi-test', 'shinpaku-kankaku', 'torihada-test', 'yume-type', 'mcgurk-test', 'mikaku-type', 'yomu-hayasa', 'kazu-shunkan', 'jikan-kankaku', 'houkou-kankaku', 'kao-kioku', 'shikou-type', 'hidarikiki', 'dress-iro', 'ao-midori', 'dunning-kruger', 'hybrid-gazou', 'sakushi-kaiten', 'sakuchou-test', 'onkan-test', 'mimi-nenrei', 'naigen-test', 'aphantasia-test', 'kyokankaku-test', 'eq-shindan', 'anger-type', 'kanpeki-do', 'kizukare', 'shinpaisei', 'nou-nenrei', 'suuji-kioku', 'stroop-test',
  'soinsu-bunkai', 'password-gen', 'koubaisu-yakusu', 'ondo-henkan', 'aspect-keisan', 'romaji-henkan', 'heikin-keisan', 'jikyu-keisan', 'zenkaku-hankaku', 'menseki-keisan',
  'naikou-gaikou', 'negative-shikou', 'smartphone-izon', 'rakkan-hikan', 'kyoukan-ryoku', 'kichoumen-zubora', 'ankan-flash', 'doutai-shiryoku', 'keisanryoku', 'chuuiryoku',
  'pet-yobou-hiyou',
  'cvr-keisan', 'cpa-keisan', 'cpc-keisan', 'cpm-keisan', 'churn-keisan', 'kyakutanka-keisan', 'listing-hiyou', 'funnel-cv', 'meo-raiten', 'kokoku-yosan', 'llmo-check',
  'wedding-style', 'venue-type', 'enshutsu-type', 'wedding-theme', 'kekkon-jikofutan', 'kekkon-junbi',
  'twinray', 'unmei-hito', 'aite-kimochi', 'shugorei', 'deai-uranai',
  'shugoshin', 'shugo-tenshi', 'aura-color', 'reikan', 'soulmate', 'ryujin',
  'hisho-nissu', 'kaikin-hantei', 'shinkyu-hantei', 'chiko-soutai',
  'senzo-ninzu', 'shinto-keisan', 'ketsuen', 'shison-sim', 'oitoko',
  'kibiki', 'shijukunichi', 'kaiki', 'niibon', 'ketsueki-iden', 'quarter-blood', 'shinzoku-hani', 'sonzoku-yobi', 'sedai-sakanobori', 'shinseki-count',
  'daigaku-shusseki', 'sotsugyo-tani', 'ryunen-tani', 'shugo-animal', 'shugorei-level', 'power-stone', 'shinkansen-car', 'teiki-kaisu', 'taxi-densha', 'ojisan-do', 'obasan-do', 'wakamono-do',
  'galaxy-collision', 'black-hole', 'shinka-sim', 'hinan-crowd', 'element-sandbox',
  'yukyu-fuyo', 'bonus-heikin', 'nyuen-nenrei', 'koreisha-itsu', 'junior-seat', 'dokushin-zei', 'bust-size', 'myakuhaku-heikin', 'akuryoku-heikin', 'arasa-hantei',
  'renai-shindan', 'renai-type', 'renai-hensachi', 'mote-do', 'risou-aite', 'renai-kachikan', 'kakehiki-type', 'matchapp-aisho', 'kekkon-tekireiki', 'koibito-itsu',
  'uwaki-do', 'uwaki-sign', 'isharyo-furin', 'tantei-hiyou', 'youikuhi', 'zaisan-bunyo', 'shouko-check', 'shinrai-do', 'kentaiki', 'uwaki-nayami',
  'kid-eigo-type', 'kid-eigo-itsukara', 'kid-tablet-muki', 'kid-gakushu-type', 'kid-yaruki', 'kid-kyozai-hiyou', 'kid-eigomimi', 'kid-jitaku', 'kid-gakushu-jikan', 'kid-naraigoto',
  'gasolinedai', 'aircon-denki', 'denkidai-keisan', 'kaden-denki', 'suidoudai', 'gasudai', 'led-setsuyaku', 'danbou-hikaku', 'ev-vs-gasoline', 'kounetsuhi-shindan',
  'koden-souba', 'shukugi-souba', 'otoshidama-souba', 'shussan-iwai-souba', 'kekkon-iwai-souba', 'uchiiwai-keisan', 'nyugaku-iwai-souba', 'mochu-checker', 'kanchu-mimai', 'chouju-iwai',
  'zeikomi-keisan', 'waribiki-keisan', 'hensachi-keisan', 'hiritsu-keisan', 'nenrei-keisan', 'roma-suji', 'hyojun-hensa', 'taiseki-keisan', 'yakubun-keisan', 'junretsu-keisan',
  'machigai-sagashi', 'shinkei-suijaku', 'shunkan-kioku', 'simon-game', 'gyakushou-kioku', 'mental-rotation', 'nakama-hazure', 'ichi-kioku', 'tango-kioku', 'schulte',
  'mosquito-on', 'hansha-shinkei', 'click-cps', 'shiryoku-test', 'shikikaku-test', 'iq-test', 'typing-sokudo', 'rhythm-test', 'mato-tap', 'gonogo-test',
  'ketsuatsu-check', 'ranning-calorie', 'biyo-taiju',
  'hairan-keisan', 'ninshin-shusu', 'seiri-cycle', 'kiso-taion',
  'kodomo-himan',
  'root-keisan', 'nijihoteishiki', 'en-menseki', 'hikkoshi-hiyou', 'shoki-hiyou',
  'sankyu-ikukyu', 'jintsuu-kankaku', 'shussan-hiyou', 'yubiwa-yosan', 'nijikai-kaihi', 'honeymoon-hiyou',
  'yakudoshi', 'shitsugyo-hoken', 'kariire-kanou',
  'kotei-shisanzei', 'loan-koujo', 'yokin-risoku', 'credit-bunkatsu', 'koteihi',
  'seiho-koujo', 'inshizei', 'shakaihoken-ryou', 'shoubyo-teate', 'koyouhoken',
  'junalcohol', 'necchusho', 'taikan-ondo', 'tanpaku', 'jidoshahoken',
  'chushajo', 'teikidai', 'youbi-keisan', 'chugen-seibo', 'shichigosan',
  'tdee-keisan', 'shussan-teate', 'haigusha-koujo', 'saishushoku-teate', 'pfc-balance',
  'mental-leap', 'kaigohoken-ryou', 'tekika-keisan', 'koutsuhi-hikazei', 'nenshu-keisan',
  'roudou-bunpai', 'metabo-handan', 'sake-type', 'maegami-shindan', 'mote-type',
  'tsundere-shindan', 'aichaku-style', 'kaiwai-shindan', 'personal-color', 'niau-kamigata',
  'kamiiro-shindan', 'motedo-shindan', 'inkya-shindan', 'tennen-do', 'yandere-shindan',
  'doubutsu-kao', 'kokkaku-shindan', 'rolemodel-shindan', 'tsuinrei-shindan', 'goiryoku-shindan',
  'moji-jikan', 'voicememo-okoshi', 'youtube-moji', 'flick-voice', 'typing-kotsu',
  'fukugyo-okoshi', 'ronbun-voice', 'nippou-voice', 'zoom-gijiroku', 'shukatsu-voice',
  'kanpeki-shugi', 'shinri-kinou', 'psychopath-shindan', 'menhera-shindan', 'kyokan-shindan',
  'shitto-do', 'renai-taishitsu', 'soushoku-nikushoku', 'myakuari-shindan', 'kekkon-ganbou',
  'kaotype-shindan', 'make-type', 'fashion-type', 'akanuke-do', 'niau-megane',
  'kyuryo-tedori', 'riekiritsu', 'kinmu-jikan', 'kakeibo-wari', 'tekishoku',
  'kinsen-kankaku', 'chokin-type', 'hougen-shindan', 'otaku-do', 'undou-shinkei',
  'chomiryo-gram', 'kome-mizu', 'onsu-gram', 'ml-gram', 'ninzu-bunryo',
  'cup-kanzan', 'shokuzai-omosa', 'oven-ondo', 'age-abura', 'pasta-ryou',
  'gohan-cal', 'dashi-wari', 'atsuryoku-jikan', 'hgm-daiyo', 'enbun-chomiryo',
  'kaitou-jikan', 'kome-shinsui', 'suihan-denki', 'nikuryo-ninzu', 'tamago-size',
  'kisei-total', 'chintai-shoki', 'menkyo-hiyou', 'soshiki-hiyou', 'seijinshiki',
  'syukatsu-hiyou', 'kaigai-ryoko', 'sotsugyo-ryoko', 'ie-kau', 'reform-hiyou',
  'shaken-hiyou', 'baiku-hiyou', 'zaitaku-cost', 'dousei-hiyou', 'omiyamairi',
  'pet-kasou', 'themepark-1day', 'diet-cost', 'biyou-iji', 'smartphone-sougaku',
  'bento-jisan', 'mybottle', 'gaishoku-nenkan', 'gacha-cost', 'denki-norikae',
  'furusato-otoku', 'taiyoukou', 'contact-cost', 'lasik-cost', 'protein-nenkan',
  'nenmatsu-nenshi', 'juku-nenkan', 'naraigoto-cost', 'nyugaku-junbi', 'bukatsu-cost',
  'daigaku-4nen', 'haka-jimai', 'souzoku-hiyou', 'pet-shoki', 'hitori-shoki',
  'camp-gear', 'golf-hajime', 'gakki-hajime', 'shikaku-cost', 'ryugaku-cost',
  'kafun-cost', 'suit-shakaijin', 'shokusenki-motodori', 'water-server', 'hoken-minaoshi'
  // 2026-09 同期追加
  'amagumo-now', 'atsusa-ranking', 'aurora-yohou', 'bbq-shisu', 'btc-tara', 'chikyu-yure',
  'conbini-mitsudo', 'crypto-zenbu', 'docchi-yumei', 'enyasu-taikan', 'fujisan-mieru', 'gelande-yuki',
  'genchi-ikura', 'heinen-hikaku', 'hiruma-nagasa', 'hiyake-timer', 'hoshizora-shisu', 'inu-sanpo-ok',
  'iss-doko', 'jinja-tera', 'jishin-live', 'kaibatsu-check', 'kaminari-alert', 'kasa-iru',
  'kiatsu-jet', 'kion-kandansa', 'kotoba-trend', 'kuuki-kirei', 'kyou-kaze', 'kyou-no-kanshin',
  'naminori-biyori', 'nankyoku-ima', 'natsu-2050', 'nettaiya-check', 'ondanka-taikan', 'renkyuu-maker',
  'rocket-uchiage', 'running-shisu', 'sakura-kaisu', 'sekai-kion', 'sekai-yasumi', 'sentaku-kawaku',
  'shio-live', 'shuumatsu-hare', 'shuumatsu-nokori', 'sofubo-jikan', 'solar-hatsuden', 'tanjobi-jiken',
  'tomodachi-kaisu', 'tsugi-renkyuu', 'umareta-hi-tenki', 'umi-mizuon', 'yasumeru-kaisu', 'yohou-shinrai',
  'yuyake-yohou',
  // fable20
  'lotka-volterra', 'queue-docchi', 'elevator-sim', 'shinrai-shinka', 'uwasa-kakusan', 'echo-chamber', 'ryukou-curve', 'tasuketsu-wana', 'manin-densha', 'jisa-shukkin', 'heya-chirakaru', 'neural-play', 'ga-route', 'coffee-milk', 'building-quake', 'tsunami-kishi', 'bank-run', 'maze-ai', 'markov-bunsho', 'kansen-agent',
  // rika
  'tsuki-michikake', 'gesshoku-nisshoku', 'denki-kairo', 'totsu-lens', 'shitsudo-roten', 'jishin-ha', 'teko-tsuriai', 'furiko-jikken', 'joutai-henka', 'mendel-iden',
  // rika
  'taiyou-ugoki', 'hoshi-ugoki', 'chisou', 'kazan-kaseigan', 'zensen-tenki', 'nagareru-mizu', 'denryu-jikai', 'kagaku-shitsuryou', 'hito-karada', 'kamu-pulley', 'kinsei-michikake',
  // rika
  'hikari-kussetsu', 'bane-nobi', 'youkaido', 'nenshou', 'chuwa-ion', 'kuuki-mizu', 'kiroku-timer', 'kassha-shigoto', 'kougousei', 'hatsuga-jouken', 'saibou-bunretsu', 'suiatsu-fuyuu',
  // rika
  'tan-shindou', 'unari-teijouha', 'denshi-haichi', 'iden-fudou', 'coriolis-henseifu', 'eratosthenes',
  // rika
  'mono-omosa', 'kaze-gomu', 'denki-toorimichi', 'hikari-oto', 'konchu-sodachi', 'kisetsu-seibutsu', 'hone-kinniku', 'amamizu-yukue', 'tenki-kion', 'atatamarikata',
  // rika
  'maku-yuso', 'rinshishitsu-maku',
  // rika 2026-11-18
  'shuukihyou',
  // brain 2026-11-18
  'sakkaku-lab',
  // wonder 2026-11-18
  'shinkai-dive',
  // rika 2026-11-18 batch
  'shokumotsu-rensa',
  'hannoushiki',
  'daniel-denchi',
  'kumo-dekikata',
  // study 2026-11-18
  'jinko-pyramid',
  // money 2026-11-18 リクエスト
  'gecen-chokin',
  // wonder 2026-11-23 リクエスト
  'hokousha-shingo',
  // play 2026-11-23 リクエスト
  'jibun-shokubutsu',
  // rika 2026-11-23 リクエスト（酵素）
  'kouso-hannou-sokudo', 'kouso-sogai',
  'kouso-shikkatsu',
  'sekken-shabondama',
  'virus-sekken-alcohol',
  'shibousan-yuuten',
  'pcr-hou',
  'tensha-honyaku-genkaku',
  'mainichi-ippo',
  'sakana-mure',
  'dance-rhythm-game',
  'minna-de-game',
  'rainen-kyou-unsei',
  'kaji-nakunattara',
  'zenin-namae-shiru',
  'biyoushi-nattara',
  'myouji-busho',
  'hakubutsukan-tsukuru',
  'ryouri-kumiawase',
  'drift-racing',
  'shooting-inseki',
  'natto-mazeru',
  'yakyu-hit-tsunagu',
  'soccer-dribble-shoot',
  'hotcake-yaku',
  'teikou-ookisa',
  'shokubutsu-mizuyari',
  'ginga-tsukuru',
  'curling-game',
  'soccer-dribble',
  'yakyu-homerun',
  'densha-komiguai',
  'namae-pen-ink',
  'random-box-secret',
  'kajitsu-denchi',
  'kaji-moehirogari',
  'tsunami-tsuyosa',
  'rika-ichimon-ittou',
  'rekishi-ichimon-ittou',
  'jishin-yure-shindo',
  'gakkou-jikan-okane',
  'soccer-free-kick',
  'gosenzo-tadoru',
  'zenkoku-yuushou',
  'yuki-kesshou-dekikata',
  'taiyoukei-tsukuru',
  'sensei-ni-nattara',
  'umareta-kazu',
  'shokuji-shouhi',
  'ringo-dekiru-made',
  'umi-nettou',
  'chikyu-10bai',
  'kuruma-tomarenai',
  'jibun-kiseichuu',
  'taiyou-made-iku',
  'meneki',
  'houbutsu-undou',
  'denryoku-netsuryou',
  'mitsudo',
  'denki-riyou',
  'hoshi-isshou',
  'katsudou-deni',
  'kagaku-heikou',
  'boyle-charles',
  'hangenki',
  'chikara-gousei',
  'kitai-atsumekata',
  'jouryuu',
  'hito-tanjou',
  'hana-jufun',
  'taifuu-shikumi',
  'medaka-tanjou',
  'seidenki-houden',
  'denki-bunkai',
  'plate-ugoki',
  'tokyo-shinbashi-ofuku',
  'minna-jishushitsu',
  'jiko-fukusei',
  'black-hole-ochiru',
  'jibun-jishushitsu',
  'hakari-tenbin',
  'kuuki-seibun',
  'jibun-seimei',
  'tsuri-chokin',
  'unchi-dekikata',
  'kinniku-tsukikata',
  'masatsu-zero',
  'inu-nadenade',
  'kami-hikouki',
  'sunadokei',
  'tanpopo-watage',
  'mizukiri-ishi',
  'hotaru-douki',
  'takibi-honoo',
  'mado-amatsubu',
  'lava-lamp',
  'purupuru-jelly',
  'domino-taoshi',
  'jishaku-furiko',
  'oto-gassei',
  'fourier-ekaki',
  'kousaten-roundabout',
  'kakusa-umareru',
  'chladni-zukei',
  'nuno-cloth',
  'ai-gakushu-nn',
  'nenkin-network',
  'ari-pheromone',
  'kaminari-houden',
  'engine-4stroke',
  'coaster-energy',
]);

export default async function handler(req, res) {
  const sim = (req.method === 'POST' ? req.body?.sim : req.query?.sim) || '';
  if (!ALLOW.has(sim)) {
    return res.status(400).json({ error: 'unknown sim' });
  }
  const key = `share:${sim}`;
  try {
    let count;
    if (req.method === 'POST') {
      count = await kv.incr(key);          // +1（アトミック）
    } else {
      count = (await kv.get(key)) || 0;    // 現在値
    }
    res.setHeader('Cache-Control', 'no-store');
    return res.status(200).json({ sim, count });
  } catch (e) {
    return res.status(500).json({ error: 'kv error' });
  }
}

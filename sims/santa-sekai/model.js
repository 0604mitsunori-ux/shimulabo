// 元のページのプログラム（計算・つまみ・グラフ）。scripts/renew_santa_sekai.py が作る
export const g = {};
(() => {
  'use strict';
  const K = {"H0": 21, "NIGHT": 8, "NMIN": 5, "NMAX": 11, "RATIO": 50, "KPH": 2, "STOP": 0, "SLED": 0, "PLACES": 6, "PER": 4, "LV": [{"n": "やさしい", "v": [7.6, 8.6], "h": [19, 20], "cw": 3.3, "awake": 0, "quiet": 0, "wave": 0, "star": [9, 14, 19]}, {"n": "ふつう", "v": [8.6, 11.2], "h": [18, 22], "cw": 2.7, "awake": 4, "quiet": 6, "wave": 0, "star": [9, 13, 17]}, {"n": "むずかしい", "v": [10.2, 12.2], "h": [17, 21.5], "cw": 2.3, "awake": 7, "quiet": 4, "wave": 1.6, "star": [8, 12, 16]}], "PERF": 0.55}, SRC = {"KIDS": 2005453953, "KIDS_Y": 2025, "LAND": 129762630.687, "BETA": 0.71, "C": 299792.458, "ISS": 8.0, "SOUND": 0.34, "TZE": 14, "TZW": -11, "G": 9.8}, CITIES = [["ライン諸島", 1.9, -157.4, "Pacific/Kiritimati"], ["サモア", -13.8, -171.8, "Pacific/Apia"], ["オークランド", -36.8, 174.8, "Pacific/Auckland"], ["フィジー", -18.1, 178.4, "Pacific/Fiji"], ["シドニー", -33.9, 151.2, "Australia/Sydney"], ["東京", 35.7, 139.7, "Asia/Tokyo"], ["札幌", 43.1, 141.4, "Asia/Tokyo"], ["ソウル", 37.6, 127.0, "Asia/Seoul"], ["パース", -31.9, 115.9, "Australia/Perth"], ["北京", 39.9, 116.4, "Asia/Shanghai"], ["マニラ", 14.6, 121.0, "Asia/Manila"], ["シンガポール", 1.3, 103.8, "Asia/Singapore"], ["ジャカルタ", -6.2, 106.8, "Asia/Jakarta"], ["バンコク", 13.8, 100.5, "Asia/Bangkok"], ["デリー", 28.6, 77.2, "Asia/Kolkata"], ["ムンバイ", 19.1, 72.9, "Asia/Kolkata"], ["ドバイ", 25.2, 55.3, "Asia/Dubai"], ["モスクワ", 55.8, 37.6, "Europe/Moscow"], ["イスタンブール", 41.0, 29.0, "Europe/Istanbul"], ["ナイロビ", -1.3, 36.8, "Africa/Nairobi"], ["カイロ", 30.0, 31.2, "Africa/Cairo"], ["ヘルシンキ", 60.2, 24.9, "Europe/Helsinki"], ["ケープタウン", -33.9, 18.4, "Africa/Johannesburg"], ["ローマ", 41.9, 12.5, "Europe/Rome"], ["ベルリン", 52.5, 13.4, "Europe/Berlin"], ["パリ", 48.9, 2.4, "Europe/Paris"], ["ラゴス", 6.5, 3.4, "Africa/Lagos"], ["ロンドン", 51.5, -0.1, "Europe/London"], ["アクラ", 5.6, -0.2, "Africa/Accra"], ["レイキャビク", 64.1, -21.9, "Atlantic/Reykjavik"], ["ヌーク", 64.2, -51.7, "America/Nuuk"], ["リオデジャネイロ", -22.9, -43.2, "America/Sao_Paulo"], ["ブエノスアイレス", -34.6, -58.4, "America/Argentina/Buenos_Aires"], ["ニューヨーク", 40.7, -74.0, "America/New_York"], ["リマ", -12.0, -77.0, "America/Lima"], ["シカゴ", 41.9, -87.6, "America/Chicago"], ["メキシコシティ", 19.4, -99.1, "America/Mexico_City"], ["デンバー", 39.7, -105.0, "America/Denver"], ["ロサンゼルス", 34.1, -118.2, "America/Los_Angeles"], ["アンカレジ", 61.2, -149.9, "America/Anchorage"], ["ホノルル", 21.3, -157.9, "Pacific/Honolulu"], ["アメリカ領サモア", -14.3, -170.7, "Pacific/Pago_Pago"]], RINGS = [[[-59.6,-80.0],[-60.2,-81.0],[-66.3,-80.3],[-59.6,-80.0]],[[-45.2,-78.0],[-43.3,-80.0],[-54.2,-80.6],[-48.7,-78.0],[-45.2,-78.0]],[[-99.0,-71.9],[-96.2,-72.5],[-102.3,-71.9],[-99.0,-71.9]],[[-68.5,-71.0],[-68.8,-72.2],[-71.1,-72.5],[-75.0,-71.7],[-72.1,-71.2],[-70.3,-68.9],[-68.5,-71.0]],[[-58.6,-64.2],[-62.0,-64.8],[-62.1,-66.2],[-65.7,-68.0],[-61.8,-70.7],[-60.8,-73.7],[-70.6,-76.6],[-77.2,-76.7],[-73.7,-77.9],[-78.0,-79.2],[-58.2,-83.2],[-28.5,-80.3],[-29.7,-79.3],[-35.6,-79.5],[-35.8,-78.3],[-17.5,-75.1],[-15.4,-73.1],[-6.9,-70.9],[27.1,-70.5],[33.9,-68.5],[38.6,-69.8],[54.5,-65.8],[61.4,-68.0],[68.9,-67.9],[69.7,-69.2],[67.8,-70.3],[69.1,-70.7],[67.9,-71.9],[69.9,-72.3],[73.9,-69.9],[88.0,-66.2],[95.8,-67.4],[99.7,-67.2],[102.8,-65.6],[106.2,-66.9],[113.6,-65.9],[119.8,-67.3],[134.8,-66.2],[135.1,-65.3],[137.5,-67.0],[145.5,-66.9],[171.2,-71.7],[163.6,-76.2],[164.7,-78.2],[167.0,-78.8],[161.8,-79.2],[159.8,-80.9],[169.4,-83.8],[180,-84.7],[180,-90],[-180,-90],[-179.1,-84.1],[-143.1,-85.0],[-153.6,-83.7],[-152.9,-82.0],[-156.8,-81.1],[-146.4,-80.3],[-155.3,-79.1],[-158.4,-76.9],[-151.3,-77.4],[-146.1,-76.5],[-146.2,-75.4],[-135.2,-74.3],[-113.9,-73.7],[-107.6,-75.2],[-100.1,-74.9],[-103.7,-72.6],[-74.9,-73.9],[-67.4,-72.5],[-68.5,-69.7],[-67.7,-67.3],[-63.0,-64.6],[-57.2,-63.5],[-58.6,-64.2]],[[-67.8,-53.9],[-65.0,-54.7],[-69.2,-55.5],[-74.7,-52.8],[-71.1,-54.1],[-69.3,-52.5],[-67.8,-53.9]],[[145.4,-40.8],[148.3,-40.9],[147.9,-43.2],[146.0,-43.5],[145.4,-40.8]],[[173.0,-40.9],[174.2,-41.3],[173.1,-43.9],[169.3,-46.6],[166.7,-46.2],[173.0,-40.9]],[[174.6,-36.2],[178.5,-37.7],[175.2,-41.7],[173.8,-39.5],[174.7,-37.4],[172.6,-34.5],[174.6,-36.2]],[[50.1,-13.6],[50.4,-15.7],[47.1,-24.9],[44.0,-25.0],[43.3,-22.1],[44.4,-16.2],[47.7,-14.6],[49.2,-12.0],[50.1,-13.6]],[[143.6,-13.8],[145.4,-15.0],[146.4,-19.0],[153.1,-26.1],[152.9,-31.6],[150.0,-37.4],[146.3,-39.0],[145.0,-37.9],[143.6,-38.8],[140.6,-38.0],[138.2,-34.4],[136.8,-35.3],[137.8,-32.9],[136.0,-34.9],[131.3,-31.5],[118.0,-35.1],[115.0,-34.2],[115.7,-31.6],[113.3,-26.1],[114.2,-26.3],[114.1,-21.8],[120.9,-19.7],[125.7,-14.2],[129.6,-15.0],[132.4,-11.1],[136.5,-11.9],[135.5,-15.0],[140.2,-17.7],[142.5,-10.7],[143.6,-13.8]],[[108.6,-6.8],[115.7,-8.4],[105.4,-6.9],[106.1,-5.9],[108.6,-6.8]],[[152.0,-5.5],[148.3,-5.7],[151.5,-4.2],[152.0,-5.5]],[[134.1,-1.2],[135.5,-3.4],[138.3,-1.7],[144.6,-3.9],[150.7,-10.6],[144.7,-7.6],[142.6,-9.3],[137.6,-8.4],[138.7,-7.3],[137.9,-5.4],[133.0,-4.1],[132.0,-2.8],[133.7,-2.2],[130.5,-0.9],[134.1,-1.2]],[[125.2,1.4],[120.2,0.2],[120.9,-1.4],[123.3,-0.6],[121.5,-1.9],[123.2,-5.3],[121.0,-2.6],[120.4,-5.5],[119.4,-5.4],[118.8,-2.8],[120.0,0.6],[125.2,1.4]],[[105.8,-5.9],[102.6,-4.2],[95.3,5.5],[97.5,5.2],[103.8,0.1],[106.1,-3.1],[105.8,-5.9]],[[117.9,1.8],[119.0,0.9],[117.8,0.8],[116.1,-4.0],[110.2,-2.9],[109.1,-0.5],[109.7,2.0],[113.0,3.1],[116.7,6.9],[119.2,5.4],[117.3,3.2],[117.9,1.8]],[[126.4,8.4],[125.4,5.6],[123.6,7.8],[121.9,7.2],[125.4,9.8],[126.4,8.4]],[[81.2,6.2],[79.9,6.8],[80.1,9.8],[81.8,7.5],[81.2,6.2]],[[121.3,18.5],[122.5,17.1],[121.7,14.3],[124.0,13.8],[124.1,12.5],[120.1,15.0],[121.3,18.5]],[[-72.6,19.9],[-68.3,18.6],[-71.4,17.6],[-74.5,18.3],[-72.3,18.7],[-73.4,19.6],[-72.6,19.9]],[[110.3,18.7],[108.6,19.4],[110.8,20.1],[110.3,18.7]],[[-79.7,22.8],[-74.2,20.3],[-77.8,19.9],[-77.1,20.4],[-78.7,21.6],[-81.8,22.6],[-85.0,21.9],[-79.7,22.8]],[[121.2,22.8],[120.7,22.0],[120.1,23.6],[121.5,25.3],[121.2,22.8]],[[15.5,38.2],[15.1,36.6],[12.4,37.6],[15.5,38.2]],[[9.2,41.2],[8.8,38.9],[8.2,41.0],[9.2,41.2]],[[141.0,37.1],[140.3,35.1],[135.8,33.5],[135.1,34.6],[131.0,33.9],[132.0,33.1],[130.2,31.4],[129.4,33.3],[132.6,35.4],[135.7,35.5],[141.4,41.4],[141.0,37.1]],[[143.9,44.2],[145.3,44.4],[145.5,43.3],[140.0,41.6],[142.0,45.6],[143.9,44.2]],[[-56.1,50.7],[-56.8,49.8],[-53.5,49.2],[-53.1,46.7],[-54.2,47.8],[-59.3,47.6],[-55.4,51.6],[-56.1,50.7]],[[143.6,50.7],[144.7,49.0],[143.2,49.3],[143.5,46.1],[142.1,46.0],[142.2,54.2],[143.6,50.7]],[[-6.8,52.3],[-10.0,51.8],[-9.7,53.9],[-6.7,55.2],[-5.7,54.6],[-6.8,52.3]],[[-3.0,58.6],[-4.1,57.6],[-2.0,57.7],[-3.1,56.0],[1.7,52.7],[1.4,51.3],[-5.2,50.0],[-3.4,51.4],[-5.3,52.0],[-4.6,53.5],[-2.9,54.0],[-6.1,56.8],[-5.0,58.6],[-3.0,58.6]],[[-85.2,65.7],[-80.1,63.7],[-87.2,63.5],[-85.2,65.7]],[[-14.5,66.5],[-13.6,65.1],[-18.7,63.5],[-22.8,64.0],[-21.8,64.4],[-24.0,64.9],[-22.2,65.4],[-24.3,65.6],[-14.5,66.5]],[[-175.0,66.6],[-169.9,66.0],[-173.0,64.3],[-178.7,66.1],[-180,65.0],[-180,69.0],[-175.0,66.6]],[[-95.6,69.1],[-99.8,69.4],[-98.2,70.1],[-95.6,69.1]],[[-90.5,69.5],[-87.4,67.2],[-85.5,69.9],[-82.6,69.7],[-81.3,67.6],[-85.8,66.6],[-93.2,62.0],[-94.7,58.9],[-92.3,57.1],[-82.3,55.1],[-79.9,51.2],[-78.6,52.6],[-79.8,54.7],[-76.5,56.5],[-78.5,58.8],[-77.3,59.9],[-78.1,62.3],[-73.8,62.4],[-69.6,61.1],[-69.3,59.0],[-67.6,58.2],[-64.6,60.3],[-61.8,56.3],[-57.3,54.6],[-55.7,52.1],[-60.0,50.2],[-66.4,50.2],[-71.1,46.8],[-65.1,49.2],[-64.5,46.2],[-61.5,45.9],[-60.5,47.0],[-59.8,45.9],[-65.4,43.5],[-66.2,44.5],[-64.4,45.3],[-67.1,45.1],[-70.7,43.0],[-70.0,41.6],[-75.5,39.5],[-75.9,37.2],[-76.3,39.2],[-75.7,35.6],[-81.3,31.4],[-80.4,25.2],[-84.1,30.1],[-93.8,29.7],[-96.6,28.3],[-97.9,22.4],[-96.3,19.3],[-94.4,18.1],[-92.0,18.7],[-90.3,21.0],[-87.1,21.5],[-88.9,15.9],[-83.4,15.3],[-83.8,11.1],[-81.4,8.8],[-79.6,9.6],[-76.8,8.6],[-71.8,12.4],[-71.7,9.1],[-69.9,12.2],[-68.2,10.6],[-61.9,10.7],[-62.4,9.9],[-57.1,6.0],[-51.3,4.2],[-50.4,-0.1],[-44.9,-1.6],[-44.6,-2.7],[-40.0,-2.9],[-35.6,-5.1],[-34.7,-7.3],[-38.7,-13.1],[-40.9,-21.9],[-47.6,-24.9],[-48.9,-28.7],[-53.8,-34.4],[-58.4,-33.9],[-56.8,-36.9],[-59.2,-38.7],[-62.3,-38.8],[-62.7,-41.0],[-65.1,-41.1],[-63.5,-42.6],[-67.3,-45.6],[-66.0,-48.1],[-69.1,-50.7],[-68.2,-52.3],[-71.0,-53.8],[-74.9,-52.3],[-75.6,-48.7],[-74.1,-46.9],[-75.6,-46.6],[-72.7,-42.4],[-74.3,-43.2],[-73.6,-37.2],[-71.4,-32.4],[-70.2,-19.8],[-71.5,-17.4],[-76.0,-14.6],[-81.2,-6.1],[-79.8,-2.7],[-80.9,-1.1],[-77.1,3.8],[-78.2,8.3],[-79.6,8.9],[-80.9,7.2],[-85.7,9.9],[-87.5,13.3],[-103.5,18.3],[-105.5,19.9],[-106.0,22.8],[-114.8,31.8],[-109.4,23.2],[-112.2,24.7],[-115.1,27.7],[-114.2,28.6],[-117.3,33.0],[-120.6,34.6],[-124.4,40.3],[-124.7,48.2],[-122.6,47.1],[-122.8,49.0],[-127.4,50.8],[-134.1,58.1],[-147.1,60.9],[-151.7,59.2],[-150.6,61.3],[-158.4,56.0],[-164.8,54.4],[-157.0,58.9],[-162.0,58.7],[-166.1,61.5],[-164.6,63.1],[-160.8,63.8],[-160.8,64.8],[-168.1,65.7],[-161.7,66.1],[-166.8,68.4],[-156.6,71.4],[-136.5,68.9],[-128.1,70.5],[-108.9,67.4],[-106.2,68.8],[-101.5,67.6],[-97.7,68.6],[-96.1,67.3],[-94.2,69.1],[-96.5,70.1],[-95.2,71.9],[-90.5,69.5]],[[-114.2,73.1],[-109.9,73.0],[-108.2,71.7],[-108.4,73.1],[-106.5,73.1],[-101.1,69.6],[-113.3,68.5],[-117.3,70.0],[-112.4,70.4],[-119.4,71.6],[-114.2,73.1]],[[-86.6,73.2],[-82.3,73.8],[-80.7,72.1],[-77.8,72.7],[-72.2,71.6],[-67.0,69.2],[-68.8,68.7],[-61.9,66.9],[-63.9,65.0],[-68.0,66.3],[-64.7,63.4],[-68.8,63.7],[-66.2,61.9],[-74.8,64.7],[-77.7,64.2],[-77.9,65.3],[-74.0,65.5],[-72.9,67.7],[-79.0,70.2],[-89.9,71.2],[-89.4,73.1],[-85.8,73.8],[-86.6,73.2]],[[-100.4,73.8],[-97.4,73.8],[-98.1,73.0],[-96.7,71.7],[-102.5,72.5],[-100.4,72.7],[-101.5,73.4],[-100.4,73.8]],[[-93.2,72.8],[-95.4,72.1],[-96.0,73.4],[-90.5,73.9],[-93.2,72.8]],[[-120.5,71.4],[-125.9,71.9],[-123.9,73.7],[-124.9,74.3],[-115.5,73.5],[-120.5,71.4]],[[-98.5,76.7],[-98.2,75],[-102.5,75.6],[-98.5,76.7]],[[-108.2,76.2],[-105.7,75.5],[-112.2,74.4],[-113.9,74.7],[-111.8,75.2],[-117.7,75.2],[-115.4,76.5],[-108.2,76.2]],[[57.5,70.7],[51.5,72.0],[55.6,75.1],[68.9,76.5],[58.5,74.3],[55.4,72.4],[57.5,70.7]],[[-94.7,77.1],[-79.8,74.9],[-89.8,74.5],[-97.1,76.8],[-94.7,77.1]],[[-116.2,77.6],[-117.1,76.5],[-122.9,76.1],[-116.2,77.6]],[[107.0,77.0],[114.1,75.8],[109.4,74.2],[127.0,73.6],[131.3,70.8],[132.3,71.8],[139.9,71.5],[139.1,72.4],[140.5,72.8],[169.6,68.7],[170.8,69.0],[170.5,70.1],[175.7,69.9],[180,69.0],[180,65.0],[177.4,64.6],[179.2,62.3],[170.3,59.9],[163.5,59.9],[162.0,58.2],[163.2,57.6],[162.1,54.9],[156.8,51.0],[155.9,56.8],[164.5,62.6],[160.1,60.5],[159.3,61.8],[156.7,61.4],[154.2,59.8],[155.0,59.1],[142.2,59.0],[135.1,54.7],[139.9,54.2],[141.4,52.2],[138.2,46.3],[127.5,39.8],[129.5,36.8],[129.1,35.1],[126.5,34.4],[126.9,36.9],[124.7,38.1],[125.3,39.6],[121.1,38.9],[121.6,40.9],[118.0,39.2],[118.9,37.4],[122.4,37.5],[119.2,34.9],[121.9,31.7],[121.7,28.2],[115.9,22.8],[110.4,20.3],[108.5,21.7],[105.9,19.8],[109.3,13.4],[109.2,11.7],[105.2,8.6],[105.1,9.9],[100.1,13.4],[99.2,9.2],[103.0,5.5],[104.2,1.3],[101.4,2.8],[98.3,7.8],[98.8,11.4],[97.2,16.9],[94.2,16.0],[94.3,18.2],[91.4,22.8],[87.0,21.5],[80.3,15.9],[79.9,10.4],[77.5,8.0],[73.5,16.0],[72.6,21.4],[70.5,20.9],[66.4,25.4],[57.4,25.7],[56.5,27.1],[54.7,26.5],[51.5,27.9],[50.1,30.1],[48.0,30.0],[51.8,24.0],[54.0,24.1],[56.4,26.4],[56.8,24.2],[59.8,22.3],[55.3,17.2],[43.5,12.6],[42.6,16.8],[34.6,28.1],[34.9,29.5],[33.9,27.6],[32.4,29.9],[37.5,18.6],[43.3,12.4],[42.7,11.7],[44.6,10.4],[51.1,12.0],[51.0,10.6],[47.7,4.2],[39.2,-4.7],[40.8,-14.7],[34.8,-19.8],[35.6,-23.7],[32.6,-25.7],[32.2,-28.8],[25.8,-33.9],[18.4,-34.1],[11.8,-18.1],[13.7,-10.7],[11.9,-5.0],[8.8,-1.1],[9.4,3.7],[8.5,4.8],[5.9,4.3],[4.3,6.3],[-2.0,4.7],[-9.0,4.8],[-16.6,12.2],[-17.6,14.7],[-16.1,18.1],[-17.0,21.9],[-5.9,35.8],[-2.2,35.2],[9.5,37.4],[11.1,36.9],[10.3,33.8],[19.1,30.3],[21.5,32.8],[33.8,31.0],[36.2,36.7],[27.6,36.7],[26.2,39.5],[33.5,42.0],[38.3,40.9],[41.7,42.0],[36.7,45.2],[39.1,47.3],[35.0,46.3],[36.3,45.1],[33.9,44.4],[32.5,45.3],[33.3,46.1],[30.7,46.6],[27.7,42.6],[28.8,41.1],[22.6,40.3],[24.0,37.7],[22.5,36.4],[19.5,41.7],[13.1,45.7],[12.6,44.1],[18.5,40.2],[16.9,40.4],[16.1,38.0],[15.4,40.0],[8.9,44.4],[3.1,43.1],[-2.1,36.7],[-8.9,36.9],[-9.4,43.0],[-1.4,44.0],[-1.2,46.0],[-4.6,48.7],[-1.6,48.6],[-1.9,49.8],[8.1,53.5],[8.5,57.1],[10.6,57.7],[9.7,55.5],[10.9,54.0],[19.7,54.4],[21.3,55.2],[21.6,57.4],[24.1,57.0],[23.3,59.2],[29.1,60.0],[21.3,60.7],[21.5,63.2],[25.4,65.1],[22.2,65.7],[17.8,62.7],[17.1,61.3],[18.8,60.1],[15.9,56.1],[12.9,55.4],[10.4,59.5],[5.7,58.6],[5.0,62.0],[14.8,67.8],[24.5,71.0],[28.2,71.2],[41.1,67.5],[38.4,66.0],[33.2,66.6],[37.0,63.8],[37.2,65.1],[39.6,64.5],[42.1,66.5],[43.9,66.1],[43.5,68.6],[46.3,68.3],[46.3,66.7],[53.7,68.9],[59.9,68.3],[60.6,69.9],[68.5,68.1],[66.7,71.0],[69.2,72.8],[72.6,72.8],[71.8,71.4],[73.7,68.4],[71.3,66.3],[72.4,66.2],[75.1,67.8],[73.1,71.4],[74.7,72.8],[76.4,71.2],[77.6,72.3],[81.5,71.8],[80.5,73.6],[86.8,73.9],[86.0,74.5],[87.2,75.1],[104.4,77.7],[107.0,77.0]],[[-100.1,78.3],[-105.2,78.4],[-104.2,78.7],[-105.5,79.3],[-100.1,78.3]],[[105.1,78.3],[99.4,77.9],[102.1,79.3],[105.1,78.3]],[[18.3,79.7],[21.5,79.0],[15.9,76.8],[10.4,79.7],[18.3,79.7]],[[25.4,80.4],[27.4,80.1],[17.4,80.3],[25.4,80.4]],[[99.9,78.9],[91.2,80.3],[95.9,81.3],[100.2,79.8],[99.9,78.9]],[[-87.0,79.7],[-85.8,79.3],[-90.8,78.2],[-96.7,80.2],[-92.4,81.3],[-87.0,79.7]],[[-68.5,83.1],[-61.9,82.6],[-76.9,79.3],[-75.4,78.5],[-80.6,76.2],[-89.5,76.5],[-88.3,77.9],[-85.0,77.5],[-88.0,78.4],[-85.1,79.3],[-86.9,80.3],[-81.8,80.5],[-91.6,81.9],[-68.5,83.1]],[[-27.1,83.5],[-20.8,82.7],[-31.9,82.2],[-12.2,81.3],[-20.0,80.2],[-17.7,80.1],[-19.7,78.8],[-18.5,77.0],[-21.7,76.6],[-19.8,76.1],[-20.7,75.2],[-19.4,74.3],[-23.6,73.3],[-22.3,72.2],[-24.8,72.3],[-21.8,70.7],[-25.5,71.4],[-26.4,70.2],[-22.3,70.1],[-39.8,65.5],[-42.8,62.7],[-43.4,60.1],[-48.3,60.9],[-51.6,63.6],[-54.0,67.2],[-50.9,69.9],[-54.7,69.6],[-54.4,70.8],[-51.4,70.6],[-55.8,71.7],[-54.7,72.6],[-58.6,75.5],[-68.5,76.1],[-71.4,77.0],[-66.8,77.4],[-73.3,78.0],[-65.7,79.4],[-68.0,80.1],[-62.7,81.8],[-44.5,81.7],[-46.8,82.6],[-27.1,83.5]]];
  const $ = id => document.getElementById(id);
  const RM = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  const TAU = Math.PI * 2, RAD = Math.PI / 180;
  const clamp = (v, a, b) => v < a ? a : v > b ? b : v, lerp = (a, b, t) => a + (b - a) * t;
  const rngOf = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const gauss = r => Math.sqrt(-2 * Math.log(r() + 1e-12)) * Math.cos(TAU * r());
  const store = { get(k) { try { return JSON.parse(localStorage.getItem('simulab:santa-sekai:' + k)); } catch (e) { return null; } }, set(k, v) { try { localStorage.setItem('simulab:santa-sekai:' + k, JSON.stringify(v)); } catch (e) {} } };

  // ==================== 音（はじめは消音） ====================
  let AC = null, sndOn = false, master = null;
  function sndInit() { if (AC) return; const C = window.AudioContext || window.webkitAudioContext; if (!C) return; AC = new C(); master = AC.createGain(); master.gain.value = 0.5; master.connect(AC.destination); }
  function tone(f, t0, d, g, type) { if (!AC || !sndOn) return; const o = AC.createOscillator(), a = AC.createGain(), t = AC.currentTime + t0; o.type = type || 'sine'; o.frequency.value = f; a.gain.setValueAtTime(0, t); a.gain.linearRampToValueAtTime(g, t + 0.008); a.gain.exponentialRampToValueAtTime(0.0008, t + d); o.connect(a); a.connect(master); o.start(t); o.stop(t + d + 0.05); }
  function bellNote(f, t0, d) { tone(f, t0, d, 0.2, 'triangle'); tone(f * 2.01, t0, d * 0.8, 0.08); tone(f * 4.1, t0, d * 0.4, 0.035); }
  function jingle(g) { [5210, 6340, 7480].forEach((f, i) => tone(f * (0.985 + Math.random() * 0.03), i * 0.006, 0.09, g)); }
  function noise(d, f, g, q) { if (!AC || !sndOn) return; const n = AC.sampleRate * d | 0, b = AC.createBuffer(1, n, AC.sampleRate), c = b.getChannelData(0); for (let i = 0; i < n; i++) c[i] = (Math.random() * 2 - 1) * (1 - i / n) ** 2; const s = AC.createBufferSource(), fl = AC.createBiquadFilter(), a = AC.createGain(); s.buffer = b; fl.type = 'bandpass'; fl.frequency.value = f; fl.Q.value = q || 0.8; a.gain.value = g; s.connect(fl); fl.connect(a); a.connect(master); s.start(); }
  // ジェームズ・ピアポント（1857年）の曲の、サビの49音。[音の高さ（半音）, 長さ（拍）]
  const E = 16, F = 17, G5 = 19, C5 = 12, D = 14;
  const SONG = [[E, 1], [E, 1], [E, 2], [E, 1], [E, 1], [E, 2], [E, 1], [G5, 1], [C5, 1.5], [D, .5], [E, 4], [F, 1], [F, 1], [F, 1.5], [F, .5], [F, 1], [E, 1], [E, 1], [E, .5], [E, .5], [E, 1], [D, 1], [D, 1], [E, 1], [D, 2], [G5, 2],
    [E, 1], [E, 1], [E, 2], [E, 1], [E, 1], [E, 2], [E, 1], [G5, 1], [C5, 1.5], [D, .5], [E, 4], [F, 1], [F, 1], [F, 1.5], [F, .5], [F, 1], [E, 1], [E, 1], [E, .5], [E, .5], [G5, 1], [G5, 1], [F, 1], [D, 1], [C5, 4]];
  const hz = n => 261.63 * Math.pow(2, n / 12);
  function playPart(i, n, beat) { let t = 0; for (let k = 0; k < n; k++) { const s = SONG[(i + k) % SONG.length]; bellNote(hz(s[0]), t, 0.55 + s[1] * 0.25); t += Math.min(s[1], 2) * beat; } }

  // ==================== ゲームの計算（絵とは別。自動テストも同じ関数を使う） ====================
  const HW = 4.2, EAVE = 4, PEAK = 6.2, CTOP = 7.6, FLAT = { 2: 4.7 };
  const roofY = (p, dx) => { const a = Math.abs(dx); return a > HW ? -1 : FLAT[p] || EAVE + (1 - a / HW) * (PEAK - EAVE); };
  const fallT = dh => Math.sqrt(2 * Math.max(0, dh) / SRC.G);
  const leadOf = (v, y) => v * fallT(y - CTOP);
  function newGame(lv, seed) {
    const L = K.LV[lv], r = rngOf(seed), g = { lv, L, r, t: 0, x: 0, y: 0, v: 0, houses: [], gifts: [], ev: [], score: 0, combo: 0, maxCombo: 0, n: 0, perf: 0, roof: 0, seen: 0, skip: 0, errs: [], cool: 0, over: false, why: '', quiet: L.quiet, ph: r() * TAU, pv: [], phh: [], place: 0, drops: 0 };
    for (let p = 0; p < K.PLACES; p++) { const q = p === 0 ? 0 : r(); g.pv.push(lerp(L.v[0], L.v[1], q)); g.phh.push(lerp(L.h[0], L.h[1], r())); }
    let x = 0;
    for (let p = 0; p < K.PLACES; p++) for (let i = 0; i < K.PER; i++) { x += g.pv[p] * (i === 0 ? (p === 0 ? 3.9 : 4.3) : lerp(2.35, 3.1, r())); if (i > 0) x = Math.max(x, g.houses[g.houses.length - 1].x + 17); g.houses.push({ i: g.houses.length, p, x, co: lerp(-1.7, 1.7, r()), given: 0, awake: false, off: 0, stay: false, passed: false, tree: r() * 3 | 0, stir: 0 }); }
    const idx = g.houses.map((h, i) => i).filter(i => i >= 3); for (let k = 0; k < L.awake; k++) { const h = g.houses[idx.splice(r() * idx.length | 0, 1)[0]]; h.awake = true; h.stay = r() < 0.45; h.off = lerp(0.35, 1.0, r()); }
    g.y = g.phh[0]; g.v = g.pv[0]; g.end = x + 26; return g;
  }
  function drop(g) { if (g.over || g.cool > 0) return false; g.cool = 0.9; g.drops++; g.gifts.push({ x0: g.x, y0: g.y - 0.6, v: g.v, t: 0, x: g.x, y: g.y - 0.6, st: 0, near: null, c: g.drops % 4, rot: 0 }); g.ev.push({ k: 'drop' }); return true; }
  function noiseUp(g, h, n) { if (h) h.stir = 1.6; if (g.L.quiet) { g.quiet = Math.max(0, g.quiet - n); if (g.quiet === 0 && !g.over) { g.over = true; g.why = 'noise'; g.ev.push({ k: 'over' }); } } }
  function step(g, dt) {
    g.t += dt; if (g.cool > 0) g.cool -= dt;
    const nx = g.houses.find(h => !h.passed && h.x + h.co > g.x + leadOf(g.v, g.y) - 1.5), p = nx ? nx.p : g.place;
    if (p !== g.place) { g.place = p; g.ev.push({ k: 'place', p }); }
    const f = 1 - Math.exp(-dt * 2.2); g.v += (g.pv[p] - g.v) * f;
    const ty = g.phh[p] + (g.L.wave ? Math.sin(g.t * 0.9 + g.ph) * g.L.wave : 0); g.y += (ty - g.y) * f; g.x += g.v * dt;
    for (const h of g.houses) {
      if (h.passed) continue; const d = h.x + h.co - g.x, ld = leadOf(g.v, g.y);
      if (h.awake && !h.stay && d < ld + g.v * h.off) { h.awake = false; g.ev.push({ k: 'off', h }); }
      if (d < -6) { h.passed = true; if (!h.given) { if (h.awake) { g.skip++; g.score += 5; g.ev.push({ k: 'skip', h }); } else g.combo = 0; } }
    }
    for (const q of g.gifts) {
      if (q.st) { q.t += dt; continue; }
      const px = q.x, py = q.y; q.t += dt; q.x = q.x0 + q.v * q.t; q.y = q.y0 - 0.5 * SRC.G * q.t * q.t;
      if (py > CTOP && q.y <= CTOP) {
        const k = (py - CTOP) / (py - q.y), xx = lerp(px, q.x, k); let b = null, bd = 13;
        for (const h of g.houses) { const d = Math.abs(xx - h.x - h.co); if (d < bd) { bd = d; b = h; } }
        q.near = b; q.err = b ? xx - b.x - b.co : null;
        if (b) {
          if (!b.given) g.errs.push(q.err);
          if (bd <= g.L.cw / 2 + 0.12 && !b.given) {
            if (b.awake) { g.seen++; g.combo = 0; q.st = 9; q.t = 0; b.given = 0; g.ev.push({ k: 'seen', h: b }); noiseUp(g, b, 2); continue; }
            const pf = bd <= K.PERF; b.given = pf ? 2 : 1; b.gt = g.t; g.n++; if (pf) g.perf++; g.combo++; g.maxCombo = Math.max(g.maxCombo, g.combo);
            const pt = (pf ? 20 : 10) + Math.min(10, g.combo - 1); g.score += pt; q.st = 9; g.ev.push({ k: 'in', h: b, pf, pt, combo: g.combo }); continue;
          }
        }
      }
      for (const h of g.houses) {
        const dx = q.x - h.x; if (Math.abs(dx) > HW) continue; let ry = roofY(h.p, dx); if (Math.abs(q.x - h.x - h.co) < g.L.cw / 2 + 0.3) ry = CTOP - 0.2;
        if (q.y <= ry) { q.y = ry; q.st = 1; q.t = 0; q.h = h; q.vx = (dx >= 0 ? 1 : -1) * 3.2; g.roof++; g.combo = 0; g.ev.push({ k: 'roof', h, q }); noiseUp(g, h, 1); break; }
      }
      if (!q.st && q.y <= 0.45) { q.y = 0.45; q.st = 2; q.t = 0; g.combo = 0; g.ev.push({ k: 'snow', q }); }
    }
    g.gifts = g.gifts.filter(q => q.st !== 9 && q.x > g.x - 60);
    if (!g.over && g.x > g.end) { g.over = true; g.why = 'done'; g.ev.push({ k: 'over' }); }
  }
  function botStep(g, sd) {   // いちばん近い家の「ちょうど」の時刻に、sd（秒）のばらつきで おす
    for (const h of g.houses) { if (h.passed || h.given || h.tried) continue; const d = h.x + h.co - g.x - g.v * fallT(g.y - 0.6 - CTOP); if (h.jit === undefined) h.jit = gauss(g.r) * sd; if (d / g.v <= h.jit) { h.tried = true; if (!h.awake) drop(g); } break; }
  }
  const starsOf = g => { const n = g.L.star.filter(s => g.n >= s).length; return g.why === 'noise' ? 0 : n; };
  function autoPlay(lv, sd, seed) { const g = newGame(lv, seed); let i = 0; while (!g.over && i++ < 60000) { botStep(g, sd); step(g, 1 / 60); g.ev.length = 0; } return g; }

  // ==================== ゲームの絵 ====================
  const PL = [
    { n: 'みなみの島の 夏の町', s: '南半球は、夏のクリスマス', sky: ['#0b2048', '#1f5a80', '#e0a77c'], far: '#1c4a6b', far2: '#163c5a', mid: '#123248', g: ['#7f9c70', '#3e5d4c'], snow: 0 },
    { n: '雪の つもる 山ざとの町', s: '山からの風が つめたい', sky: ['#0a1534', '#22386b', '#6d82b4'], far: '#6f86b6', far2: '#4c6295', mid: '#25365f', g: ['#e9f0fb', '#a4b8dc'], snow: 1 },
    { n: 'さばくの 星の町', s: '夜の さばくは 冷えるよ', sky: ['#120f38', '#3b2a63', '#b8707c'], far: '#5a3d6d', far2: '#472f5c', mid: '#33244a', g: ['#caa27c', '#80605c'], snow: 0 },
    { n: '北の国の 森', s: 'オーロラが 出ているよ', sky: ['#050d24', '#0c2a45', '#1f5a66'], far: '#2b4f6d', far2: '#1c3a56', mid: '#0f2438', g: ['#dbe9f7', '#8aa6cb'], snow: 1.5 },
    { n: '石だたみの 古い町', s: '高い塔が ならんでいるね', sky: ['#111737', '#3a3a6c', '#9d7a93'], far: '#4c4a7c', far2: '#3b3a68', mid: '#2a2a50', g: ['#e4e6f4', '#9ba2c6'], snow: 0.7 },
    { n: '大きな ビルの町', s: 'もうすぐ 世界一周！', sky: ['#0a1130', '#20376b', '#5a6da6'], far: '#2c4478', far2: '#213561', mid: '#18274b', g: ['#e6ebf6', '#98a8cb'], snow: 1 }];
  const FX = { sp: [], pops: [], rings: [], smoke: [], zoom: 1, zv: 0, arm: 0, bell: 0, blend: 1, prev: 0, cur: 0, ban: 0, fly: 0, shake: 0 };
  let G = newGame(0, 7), playing = false, demo = true, level = 0, songI = 0, stT = 0;
  function rr(c, x, y, w, h, r) { c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r); c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath(); }
  const lg = (c, x0, y0, x1, y1, a) => { const g = c.createLinearGradient(x0, y0, x1, y1); a.forEach((k, i) => g.addColorStop(i / (a.length - 1), k)); return g; };

  const GC = [['#c9302c', '#ffd977'], ['#1f7a4d', '#fff1c9'], ['#2b62a8', '#ffffff'], ['#e2a12b', '#b3261e']];
  function giftBox(c, s, k, rot, sq) { c.save(); c.rotate(rot); c.scale(1 / (sq || 1), sq || 1); const a = GC[k]; c.fillStyle = lg(c, -s, 0, s, 0, [a[0], a[0], '#fff8']); c.fillStyle = a[0]; rr(c, -s, -s, 2 * s, 2 * s, s * .16); c.fill(); c.fillStyle = 'rgba(0,0,0,.18)'; c.fillRect(-s, -s, s * .5, 2 * s); c.fillStyle = 'rgba(255,255,255,.2)'; c.fillRect(s * .55, -s, s * .45, 2 * s); c.fillStyle = a[1]; c.fillRect(-s * .22, -s, s * .44, 2 * s); c.fillRect(-s, -s * .22, 2 * s, s * .44); c.beginPath(); c.ellipse(-s * .42, -s * 1.22, s * .42, s * .24, .5, 0, TAU); c.ellipse(s * .42, -s * 1.22, s * .42, s * .24, -.5, 0, TAU); c.fill(); c.restore(); }

  function deer(c, x, y, ph, dark) {   // 横向き（右向き）・はやあしの4本足
    c.save(); c.translate(x, y); const b = Math.sin(ph * 2) * .07; c.translate(0, b); c.rotate(Math.sin(ph) * .035 - .03);
    const col = dark ? ['#4a3630', '#6d4f42'] : ['#6b4a38', '#b07f59'], legC = dark ? '#3c2b28' : '#5c3f33';
    const leg = (lx, a, back) => { const t = Math.sin(a), u2 = Math.max(0, Math.cos(a)); c.strokeStyle = legC; c.lineCap = 'round'; c.lineWidth = .2; const kx = lx + t * .42, ky = .75 - u2 * .12, fx = kx + (back ? -.12 : .02) + t * .4 - u2 * .28, fy = ky + .62 - u2 * .22; c.beginPath(); c.moveTo(lx, .15); c.lineTo(kx, ky); c.stroke(); c.lineWidth = .13; c.beginPath(); c.moveTo(kx, ky); c.lineTo(fx, fy); c.stroke(); c.fillStyle = '#211820'; c.beginPath(); c.ellipse(fx + .03, fy + .05, .11, .08, 0, 0, TAU); c.fill(); };
    leg(-.72, ph + 2.7, 1); leg(.68, ph + .5, 0);
    c.fillStyle = lg(c, -.9, .3, .9, -.6, col); c.beginPath(); c.moveTo(-1.12, -.18); c.bezierCurveTo(-1.1, -.62, -.35, -.5, .2, -.55); c.bezierCurveTo(.62, -.62, .78, -1, 1.02, -1.42); c.lineTo(1.4, -1.2); c.bezierCurveTo(1.3, -.75, 1.2, -.2, .92, .14); c.bezierCurveTo(.4, .42, -.4, .22, -.8, .3); c.bezierCurveTo(-1.1, .3, -1.16, .05, -1.12, -.18); c.fill();
    c.fillStyle = dark ? '#8b7a72' : '#efe2cf'; c.beginPath(); c.moveTo(1.08, -.95); c.quadraticCurveTo(1.36, -.6, 1.02, -.02); c.quadraticCurveTo(.86, -.4, 1.08, -.95); c.fill(); c.beginPath(); c.ellipse(-1.14, -.28, .16, .1, -.7, 0, TAU); c.fill();
    leg(-.66, ph + 3.4, 1); leg(.76, ph - .2, 0);
    c.fillStyle = lg(c, 1, -1.7, 1.9, -1, col); c.beginPath(); c.moveTo(.98, -1.5); c.quadraticCurveTo(1.2, -1.82, 1.52, -1.6); c.quadraticCurveTo(1.98, -1.42, 2.02, -1.22); c.quadraticCurveTo(1.95, -1.04, 1.62, -1.1); c.quadraticCurveTo(1.22, -1.06, 1.02, -1.2); c.fill(); c.fillStyle = '#2a1a18'; c.beginPath(); c.arc(1.97, -1.27, .085, 0, TAU); c.fill(); c.beginPath(); c.arc(1.46, -1.44, .055, 0, TAU); c.fill();
    c.fillStyle = legC; c.beginPath(); c.ellipse(1.02, -1.62, .22, .09, .5 + Math.sin(ph * 2) * .12, 0, TAU); c.fill();
    c.strokeStyle = dark ? '#8d765f' : '#dcc39a'; c.lineWidth = .09; c.beginPath(); c.moveTo(1.18, -1.68); c.quadraticCurveTo(.72, -2.05, .98, -2.62); c.moveTo(.9, -2.1); c.lineTo(.56, -2.4); c.moveTo(.88, -2.3); c.lineTo(1.2, -2.6); c.moveTo(1.28, -1.7); c.quadraticCurveTo(1.22, -2.15, 1.56, -2.55); c.moveTo(1.3, -2.05); c.lineTo(1.62, -2.16); c.stroke();
    c.strokeStyle = dark ? '#8a2420' : '#d23a31'; c.lineWidth = .15; c.beginPath(); c.moveTo(.78, -.82); c.quadraticCurveTo(1.1, -.6, 1.28, -.72); c.moveTo(-.15, -.5); c.lineTo(-.1, .28); c.stroke(); c.fillStyle = '#ffd55c'; c.beginPath(); c.arc(1.08, -.6 + Math.sin(ph * 4) * .03, .12, 0, TAU); c.fill(); c.restore();
  }
  function sled(c, sc, tilt, ph) {   // そりの中心が原点
    c.save(); c.scale(sc, sc); c.rotate(tilt);
    c.strokeStyle = 'rgba(255,220,140,.85)'; c.lineWidth = .05; c.beginPath(); c.moveTo(1.6, -.75); c.quadraticCurveTo(3, -.2, 4.6, -.28); c.lineTo(7.6, -.3); c.stroke();
    deer(c, 4.5, -.12, ph + 1.1, true); deer(c, 7.1, -.16, ph + 2.5, true); deer(c, 4.15, .1, ph, false); deer(c, 6.75, .06, ph + 1.5, false);
    c.strokeStyle = 'rgba(200,60,50,.95)'; c.lineWidth = .07; c.beginPath(); c.moveTo(1.55, -.35); c.quadraticCurveTo(2.6, .05, 4, -.25); c.lineTo(6.6, -.28); c.stroke();
    // ふくろ
    const sw = Math.sin(ph) * .04; c.fillStyle = lg(c, -2.3, 0, -.3, -1.6, ['#6b4a2f', '#c89a62']); c.beginPath(); c.moveTo(-1.95, -.3); c.bezierCurveTo(-2.6, -1.2 + sw, -2, -2 + sw, -1.35, -2.05 + sw); c.bezierCurveTo(-.5, -2.05 + sw, -.1, -1.3, -.35, -.3); c.fill();
    c.save(); c.translate(-1.55, -2.05 + sw); giftBox(c, .3, 1, -.3); c.translate(.6, .02); giftBox(c, .26, 2, .3); c.restore(); c.fillStyle = '#a67c4b'; c.beginPath(); c.ellipse(-1.28, -1.86 + sw, .78, .2, .03, 0, TAU); c.fill(); c.fillStyle = 'rgba(70,40,20,.25)'; c.beginPath(); c.moveTo(-1.95, -.4); c.quadraticCurveTo(-2.3, -1.1, -1.8, -1.7); c.quadraticCurveTo(-1.85, -.9, -1.5, -.4); c.fill();
    // サンタ
    c.save(); c.translate(.55, -.62 + Math.sin(ph * 2) * .03);
    const arm = FX.arm; c.fillStyle = lg(c, -.6, 0, .6, 0, ['#8e1c1c', '#dd3c34']); c.beginPath(); c.moveTo(-.62, .35); c.bezierCurveTo(-.78, -.5, -.45, -1.08, 0, -1.1); c.bezierCurveTo(.5, -1.08, .72, -.4, .66, .35); c.fill(); c.fillStyle = '#f7f3ee'; c.fillRect(.12, -.6, .16, .95); c.fillStyle = '#2b1f22'; c.fillRect(-.68, -.12, 1.36, .17); c.fillStyle = '#ffd55c'; c.fillRect(.08, -.15, .24, .23);
    c.fillStyle = '#f0b996'; c.beginPath(); c.arc(.12, -1.36, .4, 0, TAU); c.fill(); c.fillStyle = '#e88f78'; c.beginPath(); c.arc(.5, -1.32, .1, 0, TAU); c.arc(.28, -1.27, .08, 0, TAU); c.fill(); c.fillStyle = '#2a1a18'; c.beginPath(); c.arc(.32, -1.47, .045, 0, TAU); c.fill();
    c.fillStyle = lg(c, -.3, 0, .6, 0, ['#cfd5e4', '#fff']); c.beginPath(); c.moveTo(-.22, -1.42); c.bezierCurveTo(-.34, -.95, -.05, -.62, .22, -.62); c.bezierCurveTo(.56, -.66, .66, -.98, .5, -1.2); c.quadraticCurveTo(.3, -1.1, .22, -1.24); c.quadraticCurveTo(0, -1.2, -.02, -1.44); c.fill();
    const fl = Math.sin(ph * 2.4) * .1; c.fillStyle = lg(c, -.7, 0, .5, 0, ['#8e1c1c', '#e2453b']); c.beginPath(); c.moveTo(-.3, -1.56); c.quadraticCurveTo(-.1, -2.2, -.55, -2.12 + fl); c.quadraticCurveTo(-.9, -2.05 + fl, -1.08, -1.72 + fl * 1.6); c.quadraticCurveTo(-.7, -2.3, .02, -2.1); c.quadraticCurveTo(.42, -1.98, .5, -1.62); c.fill(); c.fillStyle = '#fbf8f3'; c.beginPath(); c.arc(-1.08, -1.66 + fl * 1.6, .16, 0, TAU); c.fill(); c.save(); c.translate(.1, -1.62); c.rotate(-.06); rr(c, -.48, -.13, .98, .26, .13); c.fill(); c.restore();
    c.strokeStyle = '#b52a26'; c.lineCap = 'round'; c.lineWidth = .34; c.beginPath(); c.moveTo(.25, -.75); c.lineTo(.85, -.4); c.stroke(); c.fillStyle = '#fff'; c.beginPath(); c.arc(.88, -.38, .16, 0, TAU); c.fill(); c.fillStyle = '#245b3d'; c.beginPath(); c.arc(1.02, -.33, .16, 0, TAU); c.fill();
    c.strokeStyle = '#d5372f'; const ax = -.3 - .7 * Math.cos(arm * 2.4 - .5), ay = -.72 + .75 * Math.sin(arm * 2.4 - .5) ; c.beginPath(); c.moveTo(-.25, -.75); c.lineTo(ax, ay); c.stroke(); c.fillStyle = '#fff'; c.beginPath(); c.arc(ax, ay, .17, 0, TAU); c.fill(); c.fillStyle = '#245b3d'; c.beginPath(); c.arc(ax - .1, ay + .04, .16, 0, TAU); c.fill(); c.restore();
    // そり本体（木と赤いぬり・金のふち）
    c.fillStyle = lg(c, -2, .4, 2, -.7, ['#6e1216', '#b32224', '#e0483c']); c.beginPath(); c.moveTo(-2.35, -1.05); c.bezierCurveTo(-2.2, -.3, -2.1, .36, -1.4, .42); c.lineTo(1.1, .42); c.bezierCurveTo(1.7, .4, 1.95, -.1, 1.75, -.72); c.bezierCurveTo(1.7, -1.05, 2.15, -1.2, 2.2, -.88); c.bezierCurveTo(2.5, -1.4, 1.5, -1.6, 1.38, -.86); c.bezierCurveTo(1.3, -.42, .9, -.32, .3, -.34); c.bezierCurveTo(-.7, -.36, -1.6, -.4, -2.05, -1.12); c.closePath(); c.fill();
    c.strokeStyle = '#ffd36b'; c.lineWidth = .09; c.beginPath(); c.moveTo(-2.3, -1.08); c.bezierCurveTo(-1.8, -.4, -.8, -.33, .3, -.33); c.bezierCurveTo(.95, -.32, 1.3, -.45, 1.38, -.9); c.stroke(); c.lineWidth = .06; c.beginPath(); c.moveTo(-1.6, .1); c.quadraticCurveTo(-.9, -.25, -.3, .08); c.quadraticCurveTo(.3, .35, .9, .02); c.stroke(); c.fillStyle = '#ffe08a'; c.beginPath(); c.arc(-.3, .06, .09, 0, TAU); c.arc(-1.62, .1, .08, 0, TAU); c.arc(.95, 0, .08, 0, TAU); c.fill();
    c.strokeStyle = '#d9a441'; c.lineWidth = .13; c.beginPath(); c.moveTo(-2.3, .92); c.lineTo(1.5, .92); c.bezierCurveTo(2.4, .9, 2.55, .2, 2.05, .12); c.stroke(); c.lineWidth = .1; c.beginPath(); for (const a of [-1.4, -.1, 1]) { c.moveTo(a, .4); c.lineTo(a - .12, .92); } c.stroke();
    c.restore();
  }
  const drawGame = () => {};
  const pop = (s, x, y, c, fs, l) => FX.pops.push({ s, x, y, c, fs: fs || 19, t: 0, l: l || 1.3 });
  const spark = (x, y, n, cs, sp, star, g) => { for (let i = 0; i < n; i++) { const a = Math.random() * TAU, v = sp * (.3 + Math.random()); FX.sp.push({ x, y, vx: Math.cos(a) * v * .7, vy: Math.sin(a) * v + sp * .5, t: 0, l: .6 + Math.random() * .8, s: .12 + Math.random() * .2, c: cs[i % cs.length], star, g }); } };
  function events() {
    for (const e of G.ev) {
      const live = playing;
      if (e.k === 'drop') { FX.arm = 1; if (live) { noise(.16, 900, .12); tone(620, 0, .12, .05); } }
      else if (e.k === 'in') { const x = e.h.x + e.h.co; spark(x, CTOP + .3, e.pf ? 26 : 14, ['#ffe27a', '#fff6cf', '#ffb84d', '#9fe8c0'], e.pf ? 8 : 5.5, true); FX.rings.push({ x, y: CTOP, t: 0, c: e.pf ? '#ffe27a' : '#fff' }); if (e.pf && !RM) FX.zv = .9; pop(e.pf ? 'ぴったり！' : 'とどいた！', x, CTOP + 3.4, e.pf ? '#ffe27a' : '#ffffff', e.pf ? 25 : 20); if (live) { const n = G.n === 24 ? 5 : 2; playPart(songI, n, .24); songI += n; if (navigator.vibrate) { try { navigator.vibrate(e.pf ? 25 : 12); } catch (x) {} } msg(e.pf ? 'ぴったり！ えんとつの まん中だ。' + (e.combo > 2 ? e.combo + '軒つづけて成功！' : '') : 'とどいた！ すやすや ねむっているよ。'); } }
      else if (e.k === 'roof') { spark(e.q.x, e.q.y + .3, 10, [PL[e.h.p].snow ? '#fff' : '#d8c4a4'], 4); if (!RM) FX.shake = .2; const q = e.q; pop('ゴトン！' + errTx(q), e.h.x, PEAK + 3.6, '#ffb3a0', 18); if (live) { tone(120, 0, .16, .3, 'triangle'); noise(.1, 240, .3); msg('屋根に ゴトン！ ' + errMsg(q)); } }
      else if (e.k === 'snow') { spark(e.q.x, .5, 12, [PL[FX.cur].snow ? '#fff' : '#d8cdb0'], 3.6); pop(errTx(e.q) || 'ぽふっ', e.q.x, 4.4, '#cfe1ff', 18); if (live) { noise(.22, 420, .16); msg('ぽふっ。' + errMsg(e.q)); } }
      else if (e.k === 'seen') { pop('みつかりそう！', e.h.x, CTOP + 3.4, '#ffb3a0', 21); if (live) { tone(520, 0, .1, .12, 'square'); tone(390, .11, .16, .1, 'square'); msg('まどが明るい家は、まだ おきているよ。あかりが消えるのを 待とう。'); } }
      else if (e.k === 'skip') { pop('しーっ…', e.h.x, PEAK + 3, '#d6e3ff', 17); if (live) msg('そっと 通りすぎたね。ねむってから、もう一度 まわるよ。'); }
      else if (e.k === 'off') { if (live) tone(880, 0, .25, .05); pop('ねたよ', e.h.x, PEAK + 3, '#ffe9a8', 16, .9); }
      else if (e.k === 'place') { FX.prev = FX.cur; FX.cur = e.p; FX.blend = 0; FX.ban = 2.6; if (live) [0, 4, 7].forEach((n, i) => tone(hz(n + 24), i * .09, .5, .05)); }
      else if (e.k === 'over') { if (live) finish(); }
    } G.ev.length = 0;
  }
  const errTx = q => q.err == null || (q.near && q.near.given) ? '' : (Math.abs(q.err).toFixed(1) + 'm ' + (q.err < 0 ? 'はやい' : 'おそい'));
  const errMsg = q => q.err == null || (q.near && q.near.given) ? 'えんとつの 少し手前で おとそう。' : q.err < 0 ? 'えんとつの ' + Math.abs(q.err).toFixed(1) + ' m 手前。もう少し あとで おとそう。' : 'えんとつを ' + q.err.toFixed(1) + ' m こえたよ。もう少し 手前で おとそう。';
  function msg(s) { $('stMsg').textContent = s; }
  function hud() {
    const L = G.L; document.querySelector('.st-hud').style.visibility = $('stCard').hidden ? '' : 'hidden'; $('hN').textContent = demo ? '' : '🎁 ' + G.n + ' / ' + G.houses.length; $('hP').textContent = demo ? '' : G.score + '点' + (G.combo > 1 ? '　' + G.combo + '連続' : '');
    $('hV').textContent = demo ? '' : 'はやさ 秒速' + G.v.toFixed(1) + 'm　高さ' + G.y.toFixed(0) + 'm'; $('hQ').textContent = demo || !L.quiet ? '' : 'しずかさ ' + '🌙'.repeat(G.quiet) + '・'.repeat(L.quiet - G.quiet);
    $('stProg').style.width = demo ? 0 : clamp(G.x / G.end * 100, 0, 100) + '%';
  }
  let hudT = 0, endT = -1, bellT = 0;
  function tickFx(dt) {
    stT += dt; for (const a of [FX.sp, FX.pops, FX.rings]) for (let i = a.length - 1; i >= 0; i--) { a[i].t += dt; if (a[i].t > (a[i].l || .7)) a.splice(i, 1); }
    for (const s of FX.sp) { s.vy -= 9 * dt * (s.trail ? .15 : 1); s.x += s.vx * dt; s.y += s.vy * dt; if (s.y < .2) { s.y = .2; s.vx *= .8; } }
    FX.arm = Math.max(0, FX.arm - dt * 2.4); FX.zoom += FX.zv * dt; FX.zv += ((1 - FX.zoom) * 90 - FX.zv * 11) * dt; FX.blend = Math.min(1, FX.blend + dt / 1.4); FX.ban = Math.max(0, FX.ban - dt);
    for (const h of G.houses) if (h.stir > 0) h.stir -= dt;
    for (const q of G.gifts) { if (!q.st) q.rot = q.t * 2.6; else if (q.st === 1) { q.vy = (q.vy === undefined ? 3.4 : q.vy) - SRC.G * dt; q.x += q.vx * dt; q.y += q.vy * dt; q.rot += q.vx * dt; const ry = Math.max(.45, roofY(q.h.p, q.x - q.h.x) + .5); if (q.y < ry) { q.y = ry; q.vy = ry < .6 ? 0 : Math.abs(q.vy) * .3; if (ry < .6) q.vx = 0; } } }
    if (!RM && Math.random() < dt * 34 && FX.fly < 1) FX.sp.push({ x: G.x - 2.6 - Math.random(), y: G.y - .8 + Math.random() * 1.4, vx: G.v * .25, vy: 0, t: 0, l: .8 + Math.random() * .7, s: .1 + Math.random() * .13, c: ['#ffe9a0', '#fff', '#ffd05a'][Math.random() * 3 | 0], star: Math.random() < .5, trail: 1 });
    if (playing && sndOn && (bellT += dt * (1.1 + G.v * .22)) > 1) { bellT = 0; jingle(.012); setTimeout(() => jingle(.007), 110); }
  }
  function frame(dt) {
    if (!G.over) { if (demo) botStep(G, .05); const n = Math.max(1, Math.ceil(dt / .017)); for (let i = 0; i < n; i++) step(G, dt / n); events(); if (demo && G.over) { startDemo(); } }
    else if (!demo) { G.x += G.v * dt * .35; FX.fly = Math.min(1, FX.fly + dt / 2.2); if (endT >= 0 && (endT += dt) > 1.7) { endT = -1; showResult(); } }
    tickFx(dt); drawGame(); if ((hudT += dt) > .1) { hudT = 0; hud(); }
  }
  function resetFx(p) { FX.sp.length = FX.pops.length = FX.rings.length = 0; FX.zoom = 1; FX.zv = 0; FX.fly = 0; FX.blend = 1; FX.prev = FX.cur = p || 0; FX.arm = 0; endT = -1; }
  function startDemo() { demo = true; playing = false; G = newGame(0, 1 + Math.random() * 1e6 | 0); const k = Math.random() * K.PLACES | 0; resetFx(0); G.place = 0; }
  function start() { g.onStart?.(); demo = false; playing = true; songI = 0; G = newGame(level, (Date.now() ^ Math.random() * 1e9) | 0); resetFx(0); FX.ban = 2.6; $('stCard').hidden = true; $('stDrop').hidden = false; hud(); { const a = $('stWrap').getBoundingClientRect(), b = $('stDrop').getBoundingClientRect(); if (a.top < 66 || b.bottom > innerHeight) window.scrollBy({ top: a.top - 72, behavior: RM ? 'auto' : 'smooth' }); } msg(level === 0 ? '白い輪が えんとつに かさなったら「おとす」！' : level === 1 ? 'はじめの町だけ、めやすの線が出るよ。屋根に当てると しずかさが へるよ。' : 'めやすの線は なし。速さと高さを見て、早めに おとそう。'); }
  function finish() { playing = false; endT = 0; $('stDrop').hidden = true; if (starsOf(G) > 0) { let t = .3; for (let i = 26; i < 37; i++) { const s = SONG[i]; bellNote(hz(s[0]), t, .7); bellNote(hz(s[0] - 5), t, .5); t += Math.min(s[1], 2) * .2; } } else [7, 5, 4].forEach((n, i) => bellNote(hz(n), .2 + i * .25, .8)); }
  const star = on => '<svg viewBox="0 0 48 48"' + (on >= 0 ? ' class="on" style="animation-delay:' + on * .22 + 's"' : '') + '><path d="M24 4l6 13 14 1.6-10.4 9.6 2.9 14L24 35l-12.5 7.2 2.9-14L4 18.600 18 17z" fill="' + (on >= 0 ? '#ffd24a' : 'rgba(255,255,255,.14)') + '" stroke="' + (on >= 0 ? '#fff3c4' : 'rgba(255,255,255,.4)') + '" stroke-width="2" stroke-linejoin="round"/></svg>';
  let last = null;
  function avgErr(g) { return g.errs.length ? g.errs.reduce((a, b) => a + Math.abs(b), 0) / g.errs.length : null; }
  function showResult() {
    const st = starsOf(G), k = 'best' + G.lv, b = store.get(k) || {}, ae = avgErr(G), rec = G.score > (b.s || 0); last = { lv: G.lv, n: G.n, s: G.score, st, pf: G.perf, ae };
    const bestE = b.e == null ? null : b.e, newE = ae != null && G.n >= 8 && (bestE == null || ae < bestE); store.set(k, { s: Math.max(b.s || 0, G.score), n: Math.max(b.n || 0, G.n), st: Math.max(b.st || 0, st), e: newE ? ae : bestE });
    const t = G.why === 'noise' ? '町が 目をさましそう！' : st === 3 ? '世界一の そり名人！' : st === 2 ? 'おみごと！ 世界一周 できた' : st === 1 ? '世界一周 できた！' : 'あと少し！ もう一度 まわろう';
    const C = $('stCard'); C.className = 'st-card res'; C.innerHTML = '<p class="t">' + t + '</p><div class="st-stars">' + [0, 1, 2].map(i => star(i < st ? i : -1)).join('') + '</div><p class="n">とどけた家 <b>' + G.n + '</b> / ' + G.houses.length + '　ぴったり <b>' + G.perf + '</b><br><b>' + G.score + '</b> 点' + (rec ? ' <span class="new">自己ベスト！</span>' : '（ベスト ' + b.s + '点）') + (ae != null ? '<br>ねらいのずれ 平均 ' + ae.toFixed(1) + ' m' + (newE && bestE != null ? ' <span class="new">上達！</span>' : bestE != null ? '（ベスト ' + bestE.toFixed(1) + ' m）' : '') : '') + '</p><div class="bt"><button type="button" id="stGo">もう1回</button>' + (st > 0 && G.lv < 2 ? '<button type="button" class="sub" id="stNx">「' + K.LV[G.lv + 1].n + '」へ</button>' : '') + '</div>';
    C.hidden = false; $('stGo').addEventListener('click', start); g.onCard?.(); if ($('stNx')) $('stNx').addEventListener('click', () => { setLv(G.lv + 1); start(); });
    msg(G.why === 'noise' ? 'ねらいは「少し手前」。明るいまどの家は、あかりが消えるまで 待とう。' : st < 3 ? 'つぎの★まで あと ' + (G.L.star[st] - G.n) + '軒。ずれの平均が 小さくなるほど 上手だよ。' : 'まんてん！ つぎは「ぴったり」の数を ふやしてみよう。');
  }
  function setLv(l) { level = l; document.querySelectorAll('[data-lv]').forEach(b => { const on = +b.dataset.lv === l; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); }); const b = store.get('best' + l); if (!playing) msg(K.LV[l].n + '：★は ' + K.LV[l].star.join('・') + '軒。' + (b ? 'ベストは ' + b.s + '点（' + b.n + '軒）。' : '')); }
  document.querySelectorAll('[data-lv]').forEach(b => b.addEventListener('click', () => { setLv(+b.dataset.lv); if (playing || !demo) start(); }));
  $('stGo').addEventListener('click', start);
  const press = e => { if (playing) { drop(G); events(); } };
  $('stDrop').addEventListener('pointerdown', e => { e.preventDefault(); press(); }); $('stDrop').addEventListener('click', e => { if (e.detail === 0) press(); });
  document.addEventListener('keydown', e => { if (e.repeat || e.code !== 'Space' || !playing || /INPUT|TEXTAREA|SELECT|A|SUMMARY|BUTTON/.test((e.target.tagName || ''))) return; e.preventDefault(); press(); });
  $('stSnd').addEventListener('click', () => { sndInit(); sndOn = !sndOn && !!AC; if (AC && AC.state === 'suspended') AC.resume(); const b = $('stSnd'); b.textContent = sndOn ? '🔔 音が出ています' : '🔇 音を出す'; b.classList.toggle('on', sndOn); b.setAttribute('aria-pressed', sndOn); if (sndOn) playPart(0, 6, .22); });

  // ==================== 太陽と時差 ====================
  function sun(ms) {   // USNO の略算式。太陽が真上にある場所の緯度・経度
    const D = ms / 864e5 + 2440587.5 - 2451545, g = (357.529 + .98560028 * D) * RAD, q = 280.459 + .98564736 * D, L = (q + 1.915 * Math.sin(g) + .020 * Math.sin(2 * g)) * RAD, e = (23.439 - 3.6e-7 * D) * RAD;
    const ra = Math.atan2(Math.cos(e) * Math.sin(L), Math.cos(L)) / RAD, dec = Math.asin(Math.sin(e) * Math.sin(L)) / RAD, gmst = 15 * (18.697374558 + 24.06570982441908 * D); let lon = (ra - gmst) % 360; if (lon > 180) lon -= 360; if (lon < -180) lon += 360; return { lat: dec, lon };
  }
  const sunAlt = (s, lat, lon) => Math.asin(Math.sin(lat * RAD) * Math.sin(s.lat * RAD) + Math.cos(lat * RAD) * Math.cos(s.lat * RAD) * Math.cos((lon - s.lon) * RAD)) / RAD;
  const dtf = {}; function tzOff(tz, ms) { try { const f = dtf[tz] || (dtf[tz] = new Intl.DateTimeFormat('en-US', { timeZone: tz, hourCycle: 'h23', year: 'numeric', month: 'numeric', day: 'numeric', hour: 'numeric', minute: 'numeric' })), o = {}; f.formatToParts(ms).forEach(p => o[p.type] = +p.value); return (Date.UTC(o.year, o.month - 1, o.day, o.hour, o.minute) - Math.floor(ms / 6e4) * 6e4) / 36e5; } catch (e) { return 0; } }
  const eveYear = d => d.getMonth() === 11 && d.getDate() > 25 ? d.getFullYear() + 1 : d.getFullYear();
  const now0 = new Date(), YR = eveYear(now0), EVE0 = Date.UTC(YR, 11, 24), CT = CITIES.map(c => ({ n: c[0], lat: c[1], lon: c[2], tz: c[3], off: tzOff(c[3], EVE0) }));

  // ==================== ② 計算 ====================
  const P = { night: K.NIGHT, ratio: K.RATIO, kph: K.KPH, stop: K.STOP, sl: K.SLED, dir: 1 }, SPAN = SRC.TZE - SRC.TZW;
  const sleds = sl => { const v = Math.pow(10, sl), m = Math.pow(10, Math.max(0, Math.floor(Math.log10(v) + 1e-9) - 1)); return Math.max(1, Math.round(v / m) * m); };
  function hours(night, dir) { const T = night + SPAN; if (dir > 0) return { T, cover: SPAN }; const r = SPAN / T, e = night / (1 + r); return { T: e, cover: e * r }; }
  function calc(q) { const h = hours(q.night, q.dir), N = SRC.KIDS * q.ratio / 100 / q.kph, k = sleds(q.sl), Ts = h.T * 3600, L = SRC.BETA * Math.sqrt(N * SRC.LAND), per = Ts * k / N, mv = Ts - N * q.stop / k, v = mv > 0 ? L / k / mv : Infinity; return { T: h.T, cover: h.cover, N, k, L, per, mv, v }; }
  const cm = n => Math.round(n).toLocaleString('ja-JP');
  function jp(n, dg) { if (n < 1e4) return cm(n); let e = Math.floor(Math.log10(n)) - (dg || 3) + 1; n = Math.round(n / 10 ** e) * 10 ** e; if (n < 1e6 && n % 1e4) return cm(n); const o = Math.floor(n / 1e8), m = Math.round((n % 1e8) / 1e4); return (o ? cm(o) + '億' : '') + (m ? cm(m) + '万' : ''); }
  function spd(v) { return !isFinite(v) ? 'まにあわない' : v >= 100 ? '秒速 ' + (v >= 1e4 ? jp(v) : cm(v)) + ' km' : v >= 1 ? '秒速 ' + v.toFixed(1) + ' km' : v >= .01 ? '秒速 ' + cm(v * 1000) + ' m' : '秒速 ' + (v * 1000).toFixed(1) + ' m'; }
  function secs(s) { return s >= 3600 ? (s / 3600).toFixed(1) + ' 時間' : s >= 60 ? (s / 60).toFixed(1) + ' 分' : s >= 1 ? s.toFixed(1) + ' 秒' : s >= .001 ? (s * 1000).toFixed(s < .01 ? 2 : 0) + ' ミリ秒' : (s * 1000).toFixed(s < 1e-4 ? 3 : 2) + ' ミリ秒'; }
  const hh = t => Number.isInteger(+t.toFixed(1)) ? t.toFixed(0) : t.toFixed(1);
  let mk0 = 0, mkV = 0;
  function calcUi() {
    const r = calc(P); $('vN').textContent = P.night + ' 時間'; $('vR').textContent = P.ratio + ' ％'; $('vK').textContent = P.kph + ' 人'; $('vS').textContent = P.stop + ' 秒'; $('vL').textContent = jp(r.k, 2) + ' 台';
    $('oT').textContent = hh(r.T) + ' 時間'; $('oT2').textContent = P.dir > 0 ? 'ねる時間 ' + P.night + ' ＋ 時差 ' + SPAN : '朝が近づいてくる'; $('oN').textContent = jp(r.N) + ' 軒'; $('oN2').textContent = '道のり 約' + jp(r.L) + ' km'; $('oS').textContent = secs(r.per); $('oS2').textContent = '1台が ' + jp(r.N / r.k) + ' 軒';
    $('oV').textContent = spd(r.v); $('oV2').textContent = isFinite(r.v) ? (r.v > SRC.C ? '光より速い！' : r.v > 30 ? '光の速さの ' + (r.v / SRC.C * 100 >= .1 ? (r.v / SRC.C * 100).toFixed(1) : (r.v / SRC.C * 100).toPrecision(1)) + '％' : r.v > SRC.SOUND ? '音の速さの ' + (r.v / SRC.SOUND).toFixed(1) + '倍' : '音より ゆっくり') : '止まる時間が 長すぎる';
    let m; if (P.dir < 0) m = '東へ飛ぶと、' + hh(r.T) + '時間で朝になってしまう。まわれたのは、時差' + SPAN + '時間のうち ' + r.cover.toFixed(1) + '時間ぶんだけ。（下の数字は、この時間で全部の家をまわるとしたら）';
    else if (!isFinite(r.v)) m = '1軒で' + P.stop + '秒ずつ止まると、それだけで時間が なくなるよ。そりは、' + (n => { const m = 10 ** Math.max(0, Math.floor(Math.log10(n)) - 2); return jp(Math.ceil(n / m) * m); })(r.N * P.stop / (r.T * 3600)) + '台より多く必要。';
    else if (r.v > SRC.C) m = '光より速く飛ぶ計算に！ それができるなら、サンタの 大きなひみつだね。';
    else if (r.v < SRC.SOUND) m = '🏅 音より ゆっくりで、しずかに 配れる！' + jp(r.k, 2) + '台で手分けすれば、1軒に ' + secs(r.per) + '。' + (P.stop < 10 ? 'つぎは、1軒で10秒以上 止まっても 間に合う台数を さがしてみよう。' : 'これなら、くつ下に そっと入れられそう。');
    else m = P.sl < .5 ? 'チャレンジ：そりの数をふやして、「音よりゆっくり」配れるようにしてみよう。' : 'いい調子！ 音より ゆっくりになるまで、あと 約' + jp(r.v / SRC.SOUND, 2) + '倍の そりがいるよ。'; $('oMsg').textContent = m; mk0 = isFinite(r.v) ? r.v : 0; meter();
  }
  const mc = $('stMeter'), mx2 = mc.getContext('2d');
  function fit(c) { const r = c.getBoundingClientRect(), d = Math.min(2, window.devicePixelRatio || 1), w = Math.round(r.width * d), h = Math.round(r.height * d); if (w && (c.width !== w || c.height !== h)) { c.width = w; c.height = h; } return [r.width, r.height, d]; }
  function meter() {
    const [w, h, d] = fit(mc), c = mx2; if (!w) return; c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, w, h); const a = 22, b = w - 22, lx = v => a + (clamp(Math.log10(v), -4, 6.3) + 4) / 10.3 * (b - a), y = 52;
    c.lineCap = 'round'; c.lineWidth = 9; c.strokeStyle = lg(c, a, 0, b, 0, ['#3f8f6b', '#e0b04a', '#c9302c']); c.beginPath(); c.moveTo(a, y); c.lineTo(b, y); c.stroke();
    c.font = '700 12px sans-serif'; c.textAlign = 'center'; for (const [n, v] of [['音', SRC.SOUND], ['宇宙ステーション', SRC.ISS], ['光', SRC.C]]) { const x = lx(v); c.strokeStyle = '#14181d'; c.lineWidth = 2; c.beginPath(); c.moveTo(x, y - 8); c.lineTo(x, y + 9); c.stroke(); c.fillStyle = '#14181d'; c.fillText(n, n.length > 3 ? x + 32 : x, y + 25); }
    c.fillStyle = '#59616c'; c.textAlign = 'left'; c.fillText('ゆっくり', a - 8, y + 25); if (!mk0) return; const x = lx(mk0); c.save(); c.translate(clamp(x - 24, 24, w - 74), 24); FX.arm = FX.arm || 0; sled(c, 7.5, 0, 1); c.restore(); c.fillStyle = '#c9302c'; c.beginPath(); c.moveTo(x, y - 3); c.lineTo(x - 6, y - 14); c.lineTo(x + 6, y - 14); c.fill();
  }
  [['sN', 'night'], ['sR', 'ratio'], ['sK', 'kph'], ['sS', 'stop'], ['sL', 'sl']].forEach(([i, k]) => { const e = $(i); if (i === 'sN') { e.min = K.NMIN; e.max = K.NMAX; } e.value = P[k]; e.addEventListener('input', () => { P[k] = +e.value; calcUi(); globeUi(); }); });

  // ==================== ② 地球 ====================
  const GL = { u: 0, play: true, off: 0, drag: null, hold: 0, stars: Array.from({ length: 120 }, () => [Math.random(), Math.random(), Math.random()]) };
  function trip(u) {   // u=0〜1 → 経過時間・時差・世界標準時
    const h = hours(P.night, P.dir), e = u * h.T, off = P.dir > 0 ? SRC.TZE - SPAN * u : SRC.TZW + h.cover * u, off0 = P.dir > 0 ? SRC.TZE : SRC.TZW, ms = EVE0 + (K.H0 - off0 + e) * 36e5; return { e, T: h.T, off, ms, lon: off * 15, lat: 12 + 38 * Math.sin(u * TAU * 3.5 * (P.dir > 0 ? 1 : h.cover / SPAN) + .6) };
  }
  function stamp(ms) { const d = new Date(ms); return d.getUTCDate() + '日 ' + d.getUTCHours() + ':' + String(d.getUTCMinutes()).padStart(2, '0'); }
  const drawGlobe = () => {};
  let gmT = 9;
  function globeUi() { const q = trip(GL.u); $('gT').value = Math.round(GL.u * 1000); $('gMsg').innerHTML = GL.u >= .999 ? (P.dir > 0 ? '🎉 <b>' + hh(q.T) + '時間</b> かけて、世界一周！ ずっと夜のままだったね。' : '🌅 <b>' + hh(q.T) + '時間</b>で 朝に つかまってしまった。西へも 飛んでみよう。') : '出発から <b>' + q.e.toFixed(1) + '時間</b>（使える時間は ' + hh(q.T) + '時間）。' + (P.dir > 0 ? '夜といっしょに 西へ進んでいるよ。' : '朝の光に 向かって進んでいるよ。'); }
  function globeTick(dt) { if (GL.play && !GL.drag) { if (GL.hold > 0) { if ((GL.hold -= dt) <= 0) { GL.u = 0; } } else { GL.u += dt / (P.dir > 0 ? 26 : 9); if (GL.u >= 1) { GL.u = 1; GL.hold = 3.2; } } GL.off *= Math.exp(-dt * .8); if ((gmT += dt) > .2) { gmT = 0; globeUi(); } } drawGlobe(); }
  const gPlay = v => { GL.play = v; $('gPlay').textContent = v ? '⏸ とめる' : '▶ うごかす'; };
  $('gPlay').addEventListener('click', () => { if (!GL.play && GL.u >= 1) { GL.u = 0; GL.hold = 0; } gPlay(!GL.play); }); $('gT').addEventListener('input', e => { gPlay(false); GL.hold = 0; GL.u = +e.target.value / 1000; globeUi(); });
  document.querySelectorAll('[data-dir]').forEach(b => b.addEventListener('click', () => { P.dir = +b.dataset.dir; document.querySelectorAll('[data-dir]').forEach(k => { const on = k === b; k.classList.toggle('on', on); k.setAttribute('aria-pressed', on); }); GL.u = 0; GL.hold = 0; GL.off = 0; gPlay(true); globeUi(); calcUi(); }));

  // ==================== ③ カウントダウンと地図 ====================
  let testNow = null; const nowMs = () => testNow == null ? Date.now() : testNow;
  function countInfo(ms) { const d = new Date(ms), y = d.getFullYear(), day = d.getMonth() === 11 ? d.getDate() : 0; if (day === 24) return { st: 'eve', to: new Date(y, 11, 25).getTime(), y }; if (day === 25) return { st: 'xmas', to: new Date(y, 11, 26).getTime(), y }; const Y1 = eveYear(d); return { st: 'wait', to: new Date(Y1, 11, 24).getTime(), y: Y1 }; }
  function countUi() {
    const m = nowMs(), q = countInfo(m), r = Math.max(0, Math.ceil((q.to - m) / 1000)), D1 = Math.floor(r / 86400), h = Math.floor(r / 3600) % 24, mi = Math.floor(r / 60) % 60, s = r % 60, z = n => String(n).padStart(2, '0'), a = new Date(m), nights = Math.round((new Date(q.to).setHours(0, 0, 0, 0) - new Date(m).setHours(0, 0, 0, 0)) / 864e5);
    $('stEve').innerHTML = q.st === 'eve' ? '🎄 今夜は クリスマスイブ！ 25日まで <b>' + z(h) + ':' + z(mi) + ':' + z(s) + '</b>' : q.st === 'xmas' ? '🎄 <b>メリークリスマス！</b> きょうは 12月25日' : '🎄 イブまで あと <b>' + (D1 ? D1 + '日 ' : '') + z(h) + ':' + z(mi) + ':' + z(s) + '</b>';
    $('cHead').textContent = q.st === 'eve' ? '今夜は クリスマスイブ！ 12月25日まで' : q.st === 'xmas' ? 'メリークリスマス！ クリスマスの のこり時間' : q.y + '年のイブ（12月24日）まで、あと ' + nights + '回 ねるだけ！';
    $('cBox').innerHTML = (q.st === 'wait' ? [[D1, '日']] : []).concat([[z(h), '時間'], [z(mi), '分'], [z(s), '秒']]).map(k => '<div><b>' + k[0] + '</b><span>' + k[1] + '</span></div>').join('');
  }
  const M0 = EVE0 - 14 * 36e5, M1 = EVE0 + 35 * 36e5, M = { live: true, ms: Date.now(), play: false };
  function cityState(t, ms) { const l = ms + tzOff(t.tz, ms) * 36e5, e = Date.UTC(new Date(l).getUTCFullYear(), 11, 24); return l < e + 18 * 36e5 ? 0 : l < e + 24 * 36e5 ? 1 : l < e + 48 * 36e5 ? 2 : 0; }
  let mapKey = '';
  function drawMap(force) {
    const ms = M.ms, key = String(Math.floor(ms / 6e4)); if (key === mapKey && !force) return; mapKey = key;
    const j = stamp(ms + 324e5), on = CT.filter(t => cityState(t, ms) === 1).map(t => t.n), dj = new Date(ms + 324e5); $('vM').textContent = '日本時間 ' + (dj.getUTCMonth() + 1) + '月' + j;
    let m; if (on.length) m = '🌙 いま24日の夜：' + on.slice(0, 7).join('・') + (on.length > 7 ? ' など' : ''); else { const f = EVE0 + 4 * 36e5; m = ms < f ? 'まだ、どこも24日の夜では ありません。いちばん早いのは キリバスのライン諸島。日本時間の 24日13時に、イブの夜（18時）が 始まります。' : '24日の夜は、世界中で 終わりました。メリークリスマス！'; }
    $('mMsg').textContent = (M.live ? '' : '（動かした時刻）') + m;
  }
  const mUi = () => { $('mNow').classList.toggle('on', M.live); $('mPlay').textContent = M.play ? '⏸ とめる' : '▶ イブの夜が動くようす'; $('mPlay').classList.toggle('on', M.play); if (!M.live) $('mT').value = (M.ms - M0) / (M1 - M0) * 1000; };
  $('mT').addEventListener('input', e => { M.live = false; M.play = false; M.ms = M0 + (M1 - M0) * e.target.value / 1000; mUi(); drawMap(true); }); $('mNow').addEventListener('click', () => { M.live = true; M.play = false; M.ms = nowMs(); mUi(); drawMap(true); }); $('mPlay').addEventListener('click', () => { M.play = !M.play; if (M.play && (M.live || M.ms >= M1 - 6e4)) M.ms = EVE0 + 2 * 36e5; if (M.play) M.live = false; mUi(); });
  let mAcc = 0; function mapTick(dt) { if (M.live) M.ms = nowMs(); else if (M.play) { M.ms += dt * 36e5 * 2; if (M.ms >= M1) { M.ms = M1; M.play = false; } mUi(); } if ((mAcc += dt) > .06) { mAcc = 0; drawMap(); } }

  // ==================== くりかえし ====================
  const VIS = { fly: true, earth: true, map: true };
  if ('IntersectionObserver' in window) { const io = new IntersectionObserver(es => es.forEach(e => VIS[e.target.dataset.m] = e.isIntersecting), { rootMargin: '40px' }); document.querySelectorAll('.cx-slot').forEach(e => io.observe(e)); }
  function size() { meter(); mapKey = ''; }
  let lt = 0, cAcc = 9, ext3 = -1e9;
  function simTick(dt) { if (VIS.fly || g.all) frame(dt); if (VIS.earth || g.all) globeTick(dt); if (VIS.map || g.all) mapTick(dt); if ((cAcc += dt) > .25) { cAcc = 0; countUi(); } }
  // 3Dの1コマごとに呼ばれる。3Dが止まっている間（画面の外など）は、下の loop が計算だけを進める
  const frame3 = dt => { ext3 = performance.now(); simTick(dt); };
  function loop(ts) { const dt = lt ? Math.min(.05, (ts - lt) / 1000) : 0; lt = ts; if (ts - ext3 > 250) simTick(dt); requestAnimationFrame(loop); }
  let rz = 0; window.addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(size, 100); });
  const shareText = () => { const r = calc(P); return last ? 'サンタのそりで ' + last.n + '軒に とどけた！（' + K.LV[last.lv].n + '・' + last.s + '点・ぴったり' + last.pf + '軒）｜サンタの世界一周 シミュレーター' : '西へ飛ぶと、夜は' + hh(hours(P.night, 1).T) + '時間に！ ' + jp(r.N) + '軒に配る速さは ' + spd(r.v) + '｜サンタの世界一周 シミュレーター'; };
  function flash(s) { const b = $('copyBtn'), o = 'けっかをコピー'; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  size(); startDemo(); for (let i = 0; i < 110; i++) { botStep(G, .02); step(G, 1 / 60); } G.ev.length = 0; calcUi(); globeUi(); countUi(); hud(); requestAnimationFrame(loop);

  // 3Dの画面へわたす物。計算とゲームのきまりは、上のプログラムのまま
  Object.assign(g, { K, SRC, CTOP, HW, EAVE, PEAK, PL, CT, RINGS, P, GL, M, M0, M1, FX, SPAN, EVE0, RM, fallT, leadOf, hours, trip, sun, sunAlt, stamp, cityState, hh, press, start, startDemo, setLv, gPlay, globeUi, calcUi, mUi, drawMap, shareText, frame: frame3,
    // 見本の飛行：p 番の町から、ちょうどよい所で落とす（通し再生・共有画像用）
    fly(p, sec = 0, seed = 7, sd = .02) { demo = true; playing = false; G = newGame(0, seed); const h = G.houses.find(k => k.p === p); G.x = h.x - 34; G.houses.forEach(k => { if (k.p < p) k.passed = true; }); G.place = p; G.v = G.pv[p]; G.y = G.phh[p]; resetFx(p); for (let i = 0; i < sec * 60; i++) { botStep(G, sd); step(G, 1 / 60); events(); tickFx(1 / 60); } },
    dirSet(d) { document.querySelector(`[data-dir="${d}"]`).click(); },
    quitPlay() { if (!playing) return; playing = false; $('stDrop').hidden = true; const C = $('stCard'); C.className = 'st-card'; C.innerHTML = '<button type="button" id="stGo">▶ そりに のる</button>'; $('stGo').addEventListener('click', start); C.hidden = false; startDemo(); hud(); },
    save() { return { P: { ...P }, u: GL.u, pl: GL.play, h: GL.hold, M: { ...M }, m: $('stMsg').textContent }; },
    back(s) { Object.assign(P, s.P); document.querySelectorAll('[data-dir]').forEach(k => { const on = +k.dataset.dir === P.dir; k.classList.toggle('on', on); k.setAttribute('aria-pressed', on); }); GL.u = s.u; GL.hold = s.h; gPlay(s.pl); Object.assign(M, s.M); mUi(); drawMap(true); calcUi(); globeUi(); startDemo(); hud(); $('stMsg').textContent = s.m; } });
  Object.defineProperties(g, { G: { get: () => G }, playing: { get: () => playing }, demo: { get: () => demo }, stT: { get: () => stT }, level: { get: () => level }, sndOn: { get: () => sndOn } });
  window.__t = {
    K, SRC, sun, sunAlt, tzOff, fallT, calc: o => calc(Object.assign({}, P, o || {})), hours, trip, countInfo: s => { const q = countInfo(new Date(s).getTime()); return q.st + ' ' + q.y; }, setNow(s) { testNow = s ? new Date(s).getTime() : null; M.live = true; countUi(); return [$('stEve').textContent, $('cHead').textContent]; },
    auto(lv, sdMs, n) { let win = 0, s3 = 0, del = 0, noi = 0; n = n || 100; for (let i = 0; i < n; i++) { const g = autoPlay(lv, sdMs / 1000, 1000 + i * 77), k = starsOf(g); if (k) win++; if (k === 3) s3++; del += g.n; if (g.why === 'noise') noi++; } return { lv, sdMs, n, win, star3: s3, avg: +(del / n).toFixed(1), noise: noi, sec: +autoPlay(lv, .05, 5).t.toFixed(0) }; },
    bot(sd) { this._b = setInterval(() => { if (playing) { botStep(G, sd || .08); } else clearInterval(this._b); }, 8); }, start(l) { setLv(l || 0); start(); }, place(p) { const h = G.houses.find(k => k.p === p); G.x = h.x - 20; G.houses.forEach(k => { if (k.p < p) k.passed = true; }); G.place = p; G.v = G.pv[p]; resetFx(p); }, prof() { return [0, 0]; }, skipEnd(n) { G.n = n; G.x = G.end; }, mapAt(ms) { M.live = false; M.ms = ms; mUi(); drawMap(true); return $('mMsg').textContent; }, globe(u) { gPlay(false); GL.u = u; GL.off = 0; globeUi(); return trip(u); },
    get s() { return { playing, demo, lv: G.lv, x: +G.x.toFixed(1), end: +G.end.toFixed(0), v: +G.v.toFixed(2), y: +G.y.toFixed(2), n: G.n, perf: G.perf, score: G.score, roof: G.roof, skip: G.skip, seen: G.seen, drops: G.drops, quiet: G.quiet, over: G.over, why: G.why, stars: starsOf(G), msg: $('stMsg').textContent }; } };
})();

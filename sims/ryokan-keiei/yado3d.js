// 旅館の3D「宿」の入口。中身は yado3d-view.js（形 bld/land/kit/tree・光 gl/sky・絵 tex/work/paint・小さな板 fx・人 cast/rig・小物 deco）
// 使い方：import { YadoView } from './yado3d.js'; const v = new YadoView(el); await v.ready; v.set({ rooms: 15, sold: 9, month: 11, time: 'yu' });
export { YadoView, DEFAULTS } from './yado3d-view.js';

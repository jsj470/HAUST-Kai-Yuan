# 河南科技大学开元校区 3D 漫游

从乾园餐厅西南角出发，沿玻璃顶扶梯上二楼，或者切到航拍视角，沿着琴湖飞到图书馆。游戏支持步行、骑电动车、驾车和自由飞行，也可以切换季节、天气与昼夜。

**[下载游戏和源码（ZIP）](https://github.com/jsj470/haust-kaiyuan-3d/archive/refs/heads/main.zip)** · [查看单文件入口](index.html) · [代码许可证](LICENSE)

https://github.com/user-attachments/assets/8080bc4b-a9d5-4268-a41b-ca9407fdf3c5

## 开始漫游

解压 ZIP，用支持 WebGL 2 的浏览器打开 `index.html`。游戏资源已经内嵌，游玩不需要安装依赖、启动服务器或联网。手机建议横屏使用。

第一次打开会看到乾园餐厅的玻璃顶扶梯。按 **1** 落地，再按 **I** 乘梯。到二楼后再按 **I** 进入餐厅。原路返回时，按 **I** 回到平台，按 **Q** 下楼。想去三楼，可以在地图搜索“乾园餐厅三楼”，前往西北门旁的露天扶梯。

| 操作 | 电脑按键 |
| --- | --- |
| 移动、环顾 | W A S D 和鼠标 |
| 步行、切换第一与第三人称 | 1，再按一次切换视角 |
| 骑电动车、驾车、航拍 | 2、3、4 |
| 打开地图、自动导览 | M、G |
| 进出建筑、乘扶梯、从平台下楼 | I、Q |
| 站定后招手、跳舞 | 第三人称下按 C、J |
| 保存无界面截图 | P |

手机上用左侧摇杆移动，滑动右侧画面转动视角。再次点“步行”切换视角，靠近梯口会出现乘梯按钮。

这是一个非官方校园漫游项目。建筑外观按照片和地图近似还原，部分室内采用示意布局，路线和尺寸仅供游戏体验。

## 修改源码

`index.html` 同时包含可编辑的游戏代码和离线资源。GitHub 网页可能无法预览这个大文件。下载后，可用仓库里的 `campus.py` 将代码、地图、模型、贴图和音频拆开。工具只需要 Python 3.9 或更高版本的标准库。

在仓库根目录运行下面的命令。第一条会生成 `src` 目录并逐字节验证拆分结果。修改源码后运行第二条，再用浏览器打开 `rebuilt.html`。工具会保留已有文件，请使用尚不存在的输出路径。

```sh
python campus.py split index.html src
python campus.py build src rebuilt.html
```

| 拆分后的路径 | 内容 |
| --- | --- |
| `src/game.js`、`src/walker.js` | 场景、漫游逻辑、角色与动作 |
| `src/qianyuan/` | 乾园餐厅的布局、立面、材质、招牌和扶梯 |
| `src/template.html`、`src/css/` | 页面结构与样式 |
| `src/data/`、`src/assets/` | 地图、字形、贴图、模型和音频 |
| `src/viewer.js`、`src/panoramas.json` | 全景浏览与场景配置 |
| `src/vendor/`、`src/third-party.txt` | 渲染引擎与第三方许可 |

例如，`src/qianyuan/stairs.js` 里的 `qLifts` 定义了两条扶梯的起终点、平台高度和行程时间。重建时请保留模板中的 `/*@ky:…*/` 引用标记，文本使用 UTF-8。

## 许可与署名

Copyright © 2026 jsj470 and contributors

项目自有代码和拆包工具采用 [GNU GPL 第 3 版](LICENSE)（`GPL-3.0-only`）。项目不提供担保。第三方代码与素材保留各自的许可和署名，详见 [第三方声明](THIRD_PARTY_NOTICES.txt)。

- 地图数据来自 [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，经 Geofabrik 获取并作本地修订。衍生地图数据库采用 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)，可从游戏设置导出。
- Three.js 采用 MIT 许可。部分建筑题字使用 Ma Shan Zheng 字形，采用 SIL OFL 1.1。
- 扫描材质与天空来自 [Poly Haven](https://polyhaven.com/license) 和 [ambientCG](https://ambientcg.com/view?id=Grass004)，采用 CC0。
- 游戏保留了跳舞时的视频原声。项目代码的 GPL 许可不涵盖该录音，录音权利归原权利人所有。

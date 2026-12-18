# 真人街景 · 居中独白

下载整个仓库并解压，双击 index.html 即可离线播放。空格播放或暂停，方向键逐帧查看。编辑字幕后可以保存字幕.txt，替换项目内的同名文件用于视频导出。

## 编辑网页

page.html 含播放器的 HTML、CSS、JavaScript 和字幕动画。编辑它之后在当前目录运行 `python3 build.py`，打开生成的 preview.html 检查效果。需要更新入口时，再用它替换 index.html。仅构建网页需要 Python 3，无需第三方库。

assets.py 从 index.html 解出无字幕的合成视频 base.mp4、时间轴 strip.jpg 和封面 still.jpg。已有文件会保留。请保留原版 index.html 作为备份。

## 导出视频和透明字幕

在 macOS 上使用 Python 3、Pillow、FFmpeg、ffprobe 和系统宋体。确保 ffmpeg 和 ffprobe 在 PATH 中。在仓库根目录运行

```sh
python3 -m pip install -r requirements.txt
python3 生成.py
```

也可运行 `zsh 一键生成.command`。修改字幕.txt 后重新导出即可。最多三行，居中同步淡入淡出。结果位于导出目录，含成片 MP4、透明字幕 MOV、PNG 和文案。新字幕不会自动生成配音。

## 替换镜头

默认使用网页内嵌的 5.47 秒合成底片。无需下载原始素材。仓库未收录完整的第三方原始视频。

如需重新剪辑，新建「替换素材」文件夹，一起放入片头.mp4、主镜头.mp4、片尾.mp4。可另放音频.m4a 或音频.wav。前 13 帧为片头，后 25 帧为片尾，其余为主镜头。输出为 1904 × 864，30 fps。生成.py 以音频时长为准，主镜头需要覆盖中间时段。

网页预览固定为 164 帧。使用同长度的音频和三段新画面时，先运行 `python3 base.py` 重建底片和缩略图，再运行 `python3 build.py`。网页默认文案在 page.html 的 copyText 文本框内修改。

街景来自 Mixkit 的[人物街拍](https://mixkit.co/free-stock-video/man-dressed-in-suit-crossing-the-street-4832/)和[城市路口](https://mixkit.co/free-stock-video/crowds-of-people-cross-a-street-junction-4401/)。翻页钟与原声取自参考视频。素材权利归各自权利人所有。

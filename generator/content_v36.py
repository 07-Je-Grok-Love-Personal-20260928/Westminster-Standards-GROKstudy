"""Original v3.6 study modules: distinguish context, doctrine, and application."""
def additions(fn):
    if fn=='index.html':
        from common import h2
        return h2('三种提问，把教义连回生活','🧭','study-compass')+"""
<div class="v36-compass">
<article style="--vc:var(--a1)"><span>📖 01 · 真理</span><h3>神在经文中说了什么？</h3><p>先找经文的说话者、听众与上下文，再综合整本圣经的见证。教会认信是受圣经检验的总结，不能反过来裁剪经文。</p><a href="wcf.html#c1">圣经与认信 →</a></article>
<article style="--vc:var(--a2)"><span>🤝 02 · 救恩</span><h3>这怎样归向基督的中保工作？</h3><p>应许在历史中展开，基督成就救赎，圣灵使人领受益处。区分成就与施行，才能避免把人的回应当作救恩根据。</p><a href="wcf.html#c8">中保与救赎 →</a></article>
<article style="--vc:var(--a3)"><span>🌱 03 · 回应</span><h3>恩典应当结出什么果子？</h3><p>称义是白白的宣告，成圣是实际的更新。二者有别，又同在与基督的联合中领受；信心领受基督，并以爱心行动。</p><a href="compare.html#density">三份文件对读 →</a></article>
</div><div class="v36-process" aria-label="学习顺序"><b>🔎 经文上下文</b><span>→</span><b>✝️ 基督的工作</b><span>→</span><b>📜 认信辨析</b><span>→</span><b>👐 生活回应</b></div>
<figure class="v36-film"><h3>🎬 半分钟，记住三遍阅读法</h3><video controls playsinline preload="none" poster="assets/media/creed-scenes.jpg" width="960" height="540"><source src="assets/media/creed-scenes.mp4" type="video/mp4"><track kind="captions" src="assets/media/creed-scenes.vtt" srclang="zh" label="中文字幕" default></video><figcaption>看经文、看中保、看回应；先读，再扫重点，最后遮挡复述。</figcaption></figure>
<p data-srcnote>学习罗盘与流程图为本站原创阅读方法；对读比利时信条3–7、22–24条，海德堡要理问答60–64、86问，以及威斯敏斯特信仰告白1、8、11、13章。不是信条原文引述。</p>
"""
    if fn=='history.html':
        from common import h2
        return h2('从背景走向判断：四个不能跳过的问题','🏛️','history-lens')+"""
<div class="v36-compass">
<article style="--vc:var(--c-cov)"><span>🗺️ 土地与语言</span><h3>谁在什么生活中听见福音？</h3><p>大学讲席、家庭教养、流亡群体与地方教会，面对的问题各有侧重。文化解释提问与表达方式；圣经判断答案是否真实。</p></article>
<article style="--vc:var(--c-law)"><span>⚖️ 权力与认信</span><h3>政治缘由是否等于教义根据？</h3><p>战争和联盟说明会议为何在此时召开，却不能单独证明某条教义。阅读每一项判断时，仍须追问它怎样从经文论证。</p></article>
<article style="--vc:var(--c-chu)"><span>⛪ 教会与传承</span><h3>文件怎样进入持续的生活？</h3><p>采纳标准只是起点；传道、要理教导、圣礼与牧养使认信进入下一代。不能只记大会日期，却忘记教会每周怎样受教。</p></article>
</div><div class="v36-process"><b>🕰️ 发生什么</b><span>→</span><b>💬 回应什么</b><span>→</span><b>📖 怎样论证</b><span>→</span><b>🌿 如何实践</b></div>
<p data-srcnote>历史阅读四问为本站学习整理。事实日期与地理位置沿用本页时间线和地图的来源；本模块没有增加未经核对的历史事件。</p>
"""
    if fn=='atlas.html':
        from common import h2
        return h2('地图的三层：位置、处境、认信','🧩','atlas-lens')+"""
<div class="v36-compass">
<article style="--vc:var(--c-rev)"><span>⌖ 位置层</span><h3>把现代定位与历史疆界分开</h3><p>真实底图用于辨认距离与方向。现代国界、行政名称和卫星影像，不能直接代替十六、十七世纪的政治地理。</p></article>
<article style="--vc:var(--c-man)"><span>⚓ 处境层</span><h3>交通与迁徙传播文本，也带来新问题</h3><p>港口、城市、大学和移民网络帮助理解教会的联系。传播路线不是因果定律，地图箭头也不代表每个人的实际行程。</p></article>
<article style="--vc:var(--c-sal)"><span>📜 认信层</span><h3>从地点回到所宣认的真理</h3><p>地图帮助定位，概念图帮助关联；教义仍需经文检验。比较欧陆与不列颠传统时，同时记住共同信仰与实际措辞差异。</p></article>
</div>
<p data-srcnote>本模块为地图阅读说明；地图数据与各地背景仍以各图的来源记录为准。现代底图不是历史测绘图。</p>
"""
    return ''

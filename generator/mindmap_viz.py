# -*- coding: utf-8 -*-
"""Interactive animated Mind Maps & Flowcharts synthesized from the user's 5 Yinxiang knowledge-base notes:
- 09b15 / 09b16 / 09b17: Westminster Shorter Catechism (107 Qs, 31 thematic branches)
- 07b12 / 07b13: Heidelberg Catechism (52 Lord's Days, 3 parts + 52-week outline)
Rendered purely as interactive, animated HTML/SVG components (NO raw static images).
"""
import html

def _e(s):
    return html.escape(str(s), quote=True)

# ==============================================================================
# 1. WSC MIND MAP DATA (Synthesized faithfully from 09b15 + 09b16 + 09b17)
# ==============================================================================
# Each part: (part_id, badge, title, color_key, icon, flow_summary, sections)
# Each section: (sec_id, title, q_range, anchor_q, summary, items)
# Each item: (q_no, topic, branches)  where branches is list of (label, [sub_points])
WSC_PARTS = [
    ("intro", "引言", "人生目的与圣经准则（1–3问）", "gold", "🎯",
     "荣耀神、永远以祂为乐 → 唯独圣经为准则 → 当信的真理 + 当尽的本分",
     [
         ("wsc-s01", "引言：人生目的与圣经", "1–3问", 1, "全书总纲：荣耀神、圣经准则、两大主轴", [
             (1, "人生的主要目的", [("核心", ["荣耀神", "永远以祂为乐"])]),
             (2, "荣耀神、以祂为乐的准则", [("神的道", ["旧约 + 新约圣经", "唯一准则"])]),
             (3, "圣经主要的教导", [("两大主轴", ["人对神——当信的真理（4–38问）", "神要人——当尽的本分（39–107问）"])]),
         ]),
     ]),
    ("believe", "第一部分", "我们当信什么（4–38问）", "blue", "📖",
     "三一真神 → 预旨·创造·护理 → 堕落与后果 → 恩典之约与基督救赎 → 圣灵施行与今生/死后益处",
     [
         ("wsc-s02", "神是怎样的神", "4–6问", 4, "神的属性、独一性与三位一体", [
             (4, "神是怎样的神", [("神是灵", ["本性·智慧·权能·圣洁·公义·恩慈·诚实", "都是无限无量、无始无终、永不改变的"])]),
             (5, "神是独一的", [("神是", ["独一无二的神", "又真又活的神"])]),
             (6, "神有三个位格", [("三位一体", ["圣父 · 圣子 · 圣灵 → 三位一体真神", "本性相同 · 权能荣耀相等"])]),
         ]),
         ("wsc-s03", "神的预旨", "7–8问", 7, "永恒旨意与两大执行", [
             (7, "神的预旨", [("四要点", ["从永远所定的旨意", "根据祂的美意", "为自己的荣耀", "预定一切将要发生的事"])]),
             (8, "执行祂的预旨", [("两途", ["创造之工", "护理之工"])]),
         ]),
         ("wsc-s04", "创造", "9–10问", 9, "六日从无造有与按神形像造人", [
             (9, "创造之工", [("四要点", ["用全能的话语", "六日之内", "从无造出万有", "都是甚好的"])]),
             (10, "神造人", [("形像与权柄", ["以知识、公义、圣洁的形像造男造女", "赐予治理一切受造之物的权柄"])]),
         ]),
         ("wsc-s05", "护理", "11–12问", 11, "保守管理万有与生命之约", [
             (11, "护理之工", [("方式与内容", ["用至极的圣洁、智慧、权能", "保守所造万物，管理一切动作"])]),
             (12, "对人特别的护理", [("生命之约", ["以完全顺服为条件与人立生命之约", "禁止吃分别善恶树的果子，若吃必受死亡刑罚"])]),
         ]),
         ("wsc-s06", "人如何堕落", "13–15问", 13, "自由意志犯罪、罪的定义与吃禁果", [
             (13, "始祖没守住被造地位", [("堕落", ["在自由意志中犯罪得罪神", "从被造的地位堕落了"])]),
             (14, "罪", [("定义", ["不遵行神的律法", "违背神的律法——都是罪"])]),
             (15, "始祖犯罪", [("行动", ["因吃了禁果，就从被造地位堕落了"])]),
         ]),
         ("wsc-s07", "堕落的后果", "16–19问", 16, "在亚当里同堕落、罪恶与愁苦境况", [
             (16, "世人和亚当一同堕落", [("立约代表", ["神与亚当立约不单为他自己，也为后裔", "按常例而生的人都在亚当初次过犯中一同犯罪、一同堕落"])]),
             (17, "堕落后世人的境况", [("两大境况", ["罪恶", "愁苦"])]),
             (18, "罪恶境况的表现", [("四层面", ["亚当初犯的罪债", "原有公义的丧失", "人性的败坏——原罪", "由原罪产生的——本罪"])]),
             (19, "愁苦境况的悲惨", [("失落与刑罚", ["丧失与神的交往，落在神的忿怒与咒诅之下", "应受今生一切愁苦死亡，及地狱永久痛苦"])]),
         ]),
         ("wsc-s08", "救恩与中保", "20–22问", 20, "永恒拣选、恩典之约与道成肉身", [
             (20, "神没有任凭世人灭亡", [("恩典之约", ["因自己的美意从永恒拣选一些人得永生", "设恩典之约，借救主救他们脱离罪恶愁苦、进入拯救地位"])]),
             (21, "选民唯一的救主耶稣基督", [("神人二性", ["神永恒中的儿子，时候满足降世为人", "神人两性分清、联合于一个位格，直到永远"])]),
             (22, "神的儿子基督成为人", [("道成肉身", ["取了真实的身体、理性的灵魂", "借圣灵能力在童贞女马利亚腹中成胎而生，但没有罪"])]),
         ]),
         ("wsc-s09", "基督的救赎之工", "23–28问", 23, "三重职分（先知/祭司/君王）与降卑/升高", [
             (23, "救主所执行的职分", [("总纲", ["在降卑与升高中执行先知、祭司、君王的职分"])]),
             (24, "先知的职分", [("启示", ["借着祂的道和圣灵", "将神的旨意指示我们，为叫我们得救"])]),
             (25, "祭司的职分", [("献祭代求", ["曾一次献为祭满足神公义的要求", "使我们与神和好，不住地为我们代求"])]),
             (26, "君王的职分", [("统治保护", ["克服我们归向祂", "管理保守我们", "阻挡并战胜祂与我们的仇敌"])]),
             (27, "基督的降卑", [("四步", ["降生为人、生在卑微环境", "处于律法之下、经受今生苦难", "受神忿怒与十字架被咒诅的死", "被埋葬，暂时服于死权之下"])]),
             (28, "基督的升高", [("四步", ["第三天从死里复活", "升天", "坐在父神的右边", "末日来审判世界"])]),
         ]),
         ("wsc-s10", "圣灵的拯救工作", "29–31问", 29, "圣灵施行救恩与有效恩召", [
             (29, "领受基督所赢得的赎罪之恩", [("施行", ["借着圣灵，使这恩典在我们心里发生效力"])]),
             (30, "圣灵如何施行救恩", [("联合", ["借圣灵的感动使我们有信心", "借有效的恩召使我们与基督联合"])]),
             (31, "有效的恩召", [("四步更新", ["觉悟自己的罪恶和愁苦", "光照我们的心认识基督", "更新我们的心志、说服我们", "接纳在福音中白白赐给我们的耶稣基督"])]),
         ]),
         ("wsc-s11", "救恩在今生的益处", "32–36问", 32, "称义、得儿子名分、成圣与五重福乐", [
             (32, "今生得的益处", [("三核心", ["称义 · 得儿子名分 · 成圣", "并今生由此而来的一切福分"])]),
             (33, "称义", [("白白恩典", ["赦免一切罪恶，悦纳我们在神面前成为义人", "因将基督的义算为我们的，只凭信心接纳"])]),
             (34, "得儿子名分", [("白白恩典", ["被收纳算作神的儿女", "享有作神儿女的一切利益与特权"])]),
             (35, "成圣", [("白白恩典", ["按神形像更新我们全人性", "越来越向罪死、向义而活"])]),
             (36, "今生带来的五重福乐", [("五福", ["确知神的慈爱", "得良心的平安", "在圣灵中的喜乐", "在恩典中长进", "在恩典中得蒙保守一直到底"])]),
         ]),
         ("wsc-s12", "救恩在死后的益处", "37–38问", 37, "死后即入荣耀与末日荣耀复活", [
             (37, "信徒死后从基督得的益处", [("魂与身", ["灵魂得以完全成圣，立刻进入荣耀里", "身体仍与基督联合，安息在坟墓里直到复活"])]),
             (38, "复活时从基督得的益处", [("三福", ["在荣耀中复活", "审判日子当众人面被主承认、宣判无罪", "完全得美福——以神为乐，直到永远"])]),
         ]),
     ]),
    ("law", "第二部分（上）", "道德律与十条诫命（39–84问）", "emerald", "📜",
     "顺服显明旨意 → 道德律与爱神爱人总纲 → 第一至第十诫（吩咐/禁止/原因） → 律法刑罚",
     [
         ("wsc-s13", "道德律与十诫总纲", "39–44问", 39, "本分、准则、十诫总纲与序言", [
             (39, "神要人当尽的本分", [("核心", ["顺服祂显明的旨意"])]),
             (40, "顺服祂的准则", [("准则", ["道德律"])]),
             (41, "道德律主要表现在", [("载体", ["十条诫命中"])]),
             (42, "十诫的总纲", [("两大爱", ["尽心、尽性、尽意、尽力爱主我们的神", "爱人如己（太 22:37-40）"])]),
             (43, "十诫的序言", [("立约根基", ["我是耶和华你的神，曾将你从埃及地为奴之家领出来"])]),
             (44, "十诫序言的教训", [("理由", ["耶和华是主、是我们的神、是我们的救主 → 应当遵守祂一切诫命"])]),
         ]),
         ("wsc-s14", "第一诫：独一敬拜对象", "45–48问", 45, "除了我以外，不可有别的神", [
             (45, "第一条诫命", [("条文", ["除了我以外，你不可有别的神"])]),
             (46, "第一诫吩咐", [("正要求", ["认识并承认祂是独一真神、我们的神", "敬拜荣耀祂"])]),
             (47, "第一诫禁止", [("反禁止", ["弃绝真神（不敬拜、不荣耀、不以祂为神）", "将唯独归给神的敬拜与荣耀归给受造物"])]),
             (48, "「除了我以外」的意思", [("警戒", ["鉴察万物的神留心察看，十分憎恶人敬拜别神"])]),
         ]),
         ("wsc-s15", "第二诫：敬拜的规范", "49–52问", 49, "不可雕刻跪拜偶像，按圣经敬拜", [
             (49, "第二条诫命", [("条文", ["不可雕刻偶像、作形像、跪拜侍奉；神是忌邪的神，恨我必追讨、爱我发慈爱直到千代"])]),
             (50, "第二诫吩咐", [("正要求", ["领受、进行、保持纯全圣经所规定的一切宗教崇拜与规则"])]),
             (51, "第二诫禁止", [("反禁止", ["用各种形像敬拜神", "用圣经所未规定的任何方法敬拜祂"])]),
             (52, "当守第二诫的原因", [("三因", ["唯独神在我们身上有主权", "我们是祂的子民", "神要我们专心敬拜祂"])]),
         ]),
         ("wsc-s16", "第三诫：尊崇神的圣名", "53–56问", 53, "不可妄称耶和华你神的名", [
             (53, "第三条诫命", [("条文", ["不可妄称耶和华你神的名，妄称的耶和华必不以他为无罪"])]),
             (54, "第三诫吩咐", [("正要求", ["存圣洁恭敬的心使用神的名字、尊称、属性、规则、圣经的话和作为"])]),
             (55, "第三诫禁止", [("反禁止", ["亵渎或妄用神借以彰显自己的一切事物"])]),
             (56, "当守第三诫的原因", [("警戒", ["犯此诫虽能逃脱人的刑罚，却不能逃脱神公义的审判"])]),
         ]),
         ("wsc-s17", "第四诫：守主日安息为圣", "57–62问", 57, "当记念安息日守为圣日", [
             (57, "第四条诫命", [("条文", ["六日劳碌作工，第七日守安息日；因耶和华六日造天地海、第七日安息赐福定为圣日"])]),
             (58, "第四诫吩咐", [("正要求", ["按圣经规定，每七日内的一整天守为神的圣安息日"])]),
             (59, "安息日的更改", [("主日", ["创世至基督复活为第七日", "基督复活后改定七日头一日为基督徒安息日，直到世界末了"])]),
             (60, "守安息日为圣", [("方式", ["整天圣洁安息，停下平时合法俗事与娱乐（除必需与怜悯事外）", "整日归与神，同众人或在家中敬拜神"])]),
             (61, "第四诫禁止", [("反禁止", ["忽略敷衍安息日本分、闲懒怠惰作有罪的事", "思想谈论办理不必要俗事与娱乐"])]),
             (62, "当守安息日的原因", [("因由", ["神赐六日作自己工作，特留第七日作祂的日子，给我们作榜样并赐福安息日"])]),
         ]),
         ("wsc-s18", "第五诫：孝敬与等次尊荣", "63–66问", 63, "当孝敬父母，使日子长久", [
             (63, "第五条诫命", [("条文", ["当孝敬父母，使你的日子在耶和华所赐地上得以长久"])]),
             (64, "第五诫吩咐", [("正要求", ["保守各人名誉，无论在上、在下或平等，按等次地位向他尽本分"])]),
             (65, "第五诫禁止", [("反禁止", ["轻忽或损害各人按等次地位所当得的尊贵与侍奉"])]),
             (66, "当守第五诫的原因", [("应许", ["凡遵守者（就荣耀神与自己有益而言）神应许在世得享长寿与繁荣"])]),
         ]),
         ("wsc-s19", "第六诫：保全生命", "67–69问", 67, "不可杀人", [
             (67, "第六条诫命", [("条文", ["不可杀人"])]),
             (68, "第六诫吩咐", [("正要求", ["尽力依法保全自己与别人的生命"])]),
             (69, "第六诫禁止", [("反禁止", ["自杀、非法杀人，及一切关于害人的事"])]),
         ]),
         ("wsc-s20", "第七诫：保守纯洁", "70–72问", 70, "不可奸淫", [
             (70, "第七条诫命", [("条文", ["不可奸淫"])]),
             (71, "第七诫吩咐", [("正要求", ["在心思、言语、行为举止上都要保守自己与别人的纯洁"])]),
             (72, "第七诫禁止", [("反禁止", ["一切不纯洁的意念、言语和行为"])]),
         ]),
         ("wsc-s21", "第八诫：合法财富", "73–75问", 73, "不可偷盗", [
             (73, "第八条诫命", [("条文", ["不可偷盗"])]),
             (74, "第八诫吩咐", [("正要求", ["合法获得并增进自己与别人的财富"])]),
             (75, "第八诫禁止", [("反禁止", ["非法妨碍自己与别人财富的增进"])]),
         ]),
         ("wsc-s22", "第九诫：诚实与名誉", "76–78问", 76, "不可作假见证陷害人", [
             (76, "第九条诫命", [("条文", ["不可作假见证陷害人"])]),
             (77, "第九诫吩咐", [("正要求", ["与人交往总要诚实，保守自己与别人的名誉，作见证更当如此"])]),
             (78, "第九诫禁止", [("反禁止", ["作一切不合乎真理、损害自己或别人名誉的事"])]),
         ]),
         ("wsc-s23", "第十诫：知足与爱心", "79–81问", 79, "不可贪恋邻舍一切所有的", [
             (79, "第十条诫命", [("条文", ["不可贪恋人的房屋、妻子、仆婢、牛驴及一切所有的"])]),
             (80, "第十诫吩咐", [("正要求", ["无论处何境遇总要知足，对别人和其一切所有存正当爱心"])]),
             (81, "第十诫禁止", [("反禁止", ["不满意自己境遇、嫉妒别人福分、对人所有起贪恋私心"])]),
         ]),
         ("wsc-s24", "律法的刑罚", "82–84问", 82, "人不能守全律法与罪的刑罚", [
             (82, "人不能完全遵守神诫命", [("实况", ["始祖堕落以来除主耶稣外无人能守全", "在意念、言语、行为上天天违背神诫命"])]),
             (83, "违背诫命的罪轻重不同", [("差异", ["因罪本身轻重与犯罪情形不同，有的罪在神眼中比别的更可恶"])]),
             (84, "每一次犯罪都当受刑罚", [("刑罚", ["每次所犯的罪，今生与来生都当受神的义怒和咒诅"])]),
         ]),
     ]),
    ("means", "第二部分（下）", "得救之法 · 蒙恩之道 · 主祷文（85–107问）", "violet", "🙏",
     "信靠基督与悔改得生 → 圣经（读听行） → 圣礼（洗礼与圣餐） → 祷告与主祷文六祈求",
     [
         ("wsc-s25", "得救之法", "85–88问", 85, "信靠基督、悔改得生与外在蒙恩之道", [
             (85, "逃脱神义怒咒诅的吩咐", [("三要求", ["信服耶稣基督", "悔改以致得永生", "勤用基督所设立一切外在蒙恩之道"])]),
             (86, "信靠耶稣基督", [("真信心", ["神所赐的救恩", "照福音信息与劝勉接纳基督，唯独靠祂得救"])]),
             (87, "悔改以至得生", [("真悔改", ["救赎恩典：真觉悟自己的罪、确知神在基督里的恩慈", "痛心懊悔、恨恶离开罪，归向神立志竭力顺服"])]),
             (88, "外在的蒙恩之道", [("三管道", ["圣经 · 圣礼 · 祷告 → 有效叫蒙选的人得救"])]),
         ]),
         ("wsc-s26", "圣经是蒙恩的凭借", "89–90问", 89, "读经听道的效力与正确态度", [
             (89, "圣经有救赎的效力", [("圣灵工作", ["借读经、听道使罪人醒悟归正", "借信心在成圣与安慰上被建立以致得救"])]),
             (90, "怎么读、听才有救赎效力", [("三步", ["以留心、殷勤、预备、祷告的态度学习圣经", "用信心和爱心领受存在心里", "在日常生活中实行出来"])]),
         ]),
         ("wsc-s27", "圣礼是蒙恩的凭借", "91–93问", 91, "圣礼效力之源与两项圣礼", [
             (91, "圣礼有救赎的效力", [("非礼本身", ["不是圣礼本身或行礼人有能力", "乃是基督所赐的恩典与圣灵在凭信领受者心中的工作"])]),
             (92, "圣礼的定义", [("印记", ["基督设立的仪式，用具体之物将基督与新约益处向信徒表明、印证并应用在心里"])]),
             (93, "圣礼有两个", [("两礼", ["洗礼 · 圣餐"])]),
         ]),
         ("wsc-s28", "洗礼", "94–95问", 94, "奉三一之名施洗与受洗对象", [
             (94, "洗礼", [("表明印证", ["奉父、子、圣灵的名用水施洗", "表明印证：①与基督连接 ②有份于恩约福分 ③成为属乎主的人"])]),
             (95, "谁当受洗礼", [("对象", ["有形教会以外者：须承认信靠并顺服基督才可受洗", "有形教会内信徒的婴孩"])]),
         ]),
         ("wsc-s29", "圣餐", "96–97问", 96, "领受饼酒、凭信分领与省察", [
             (96, "圣餐", [("灵性喂养", ["按基督规定授受饼和酒，表明主的死", "按理领受者凭信心（非肉体）分领主身体和血的一切恩惠，在恩典中长进"])]),
             (97, "按理领受主餐", [("省察", ["省察自己：有无属灵知识分辨主身、能否凭信心吃喝、有无悔改爱心顺服之心", "免得因不按理吃喝自取审判"])]),
         ]),
         ("wsc-s30", "祷告是蒙恩的凭借", "98–99问", 98, "祷告的定义与主祷文准则", [
             (98, "祷告", [("三要素", ["奉基督的名认自己的罪", "诚实感谢神诸般恩惠", "向神祈求心中所愿合乎神旨意的事"])]),
             (99, "祷告的准则", [("准则", ["全本圣经都教导怎样祷告", "主基督教导的主祷文特为我们的祷告准则"])]),
         ]),
         ("wsc-s31", "主祷文（序言·六祈求·结语）", "100–107问", 100, "我们在天上的父至阿们", [
             (100, "主祷文开头的教导", [("天上的父", ["存圣洁恭敬、坦然无惧的心如儿女亲近父亲", "笃信祂肯帮助也能帮助；教导我们与别人同祷、为他人代祷"])]),
             (101, "第一祈求：尊神名为圣", [("荣耀神名", ["求神赐力量使我们和众人随处荣耀祂的名", "求神为自己荣耀处理万事"])]),
             (102, "第二祈求：愿神国降临", [("神国拓展", ["撒但的国败坏", "恩典的国兴盛使选民进入", "荣耀的国早日降临常久在内"])]),
             (103, "第三祈求：愿神旨成就", [("顺服旨意", ["求神使我们凡事甘心乐意学习、遵从、顺服祂旨意，如同天上天使"])]),
             (104, "第四祈求：赐日用饮食", [("日常供应", ["求神开恩赐我们所需用的美善之物，与众人同享祂赐福"])]),
             (105, "第五祈求：免我们的债", [("赦罪饶恕", ["求神因基督缘故白白饶恕一切罪", "借神恩典从内心饶恕别人"])]),
             (106, "第六祈求：救离试探凶恶", [("保守得胜", ["求神保守脱离犯罪试探", "被试探时扶助拯救我们"])]),
             (107, "主祷文结语与「阿们」", [("颂赞确信", ["唯独从神来的祷告使我们得帮助，将国度权柄荣耀归于祂", "「阿们」见证内心渴望，确信祈求被垂听"])]),
         ]),
     ]),
]

# ==============================================================================
# 2. HEIDELBERG CATECHISM MIND MAP DATA (Synthesized from 07b12 + 07b13)
# ==============================================================================
# Each part: (part_id, badge, title, color_key, icon, flow_summary, groups)
# Each group: (gid, gtitle, ld_range, lords_days)
# Each ld: (ld_no, q_range, outline_title, theme_07b13, points)
#   points: list of (keypoint, summary)
HC_PARTS = [
    ("hc-intro", "序言", "唯一的安慰与三一上帝（主日 1 · 1–2问）", "gold", "🕊️",
     "生死间我属三一真神（子救赎·父保守·灵确据） → 必须知道三件事：愁苦 · 救赎 · 感恩",
     [
         ("hc-g0", "总纲：唯一的安慰", "主日 1", [
             (1, "1–2问", "我们唯一的安慰与三位一体的上帝", "唯一的安慰", [
                 ("生死间我属谁", "不属我，乃属信实救主耶稣基督（宝血救赎保守）、父神（预旨叫万事效力）、圣灵（赐永生确据、甘心乐意为祂而活）"),
                 ("必须知道三件事", "① 愁苦（主日 1–4） ② 救赎（主日 5–31） ③ 感恩（主日 32–52）"),
             ]),
         ]),
     ]),
    ("hc-misery", "第一部", "我们的罪恶与愁苦（主日 2–4 · 3–11问）", "rose", "💔",
     "从律法知愁苦（爱神爱人） → 败坏源自始祖、唯有圣灵重生 → 神公义厌恶原罪本罪必施刑罚",
     [
         ("hc-g1", "罪恶、败坏与神的公义", "主日 2–4", [
             (2, "3–5问", "我们的罪恶与愁苦 · 约当中的律法与真正的爱", "律法", [
                 ("律法知愁苦", "从神的律法知道自己的愁苦；律法要求爱神、爱人（太 22:37-40）"),
                 ("不能遵守", "人的本性倾向恨神、恨人，无法完全遵守诫命"),
             ]),
             (3, "6–8问", "神的形像与神的荣耀", "人的败坏", [
                 ("神没造邪恶", "神造人本是善的，有真理的仁义和圣洁，能正确认识、爱神、荣耀神"),
                 ("败坏与重生", "败坏源自始祖乐园堕落悖逆，罪恶里怀胎出生；唯借圣灵重生方能脱离败坏"),
             ]),
             (4, "9–11问", "神的公义与立约之爱", "神的公义", [
                 ("公义的体现", "神造人已赐行律法能力，人因魔鬼试探自甘悖逆剥夺了恩赐"),
                 ("公义与刑罚", "神厌恶原罪与本罪，干犯神威严的罪必受今生与永世身体灵魂的极刑"),
             ]),
         ]),
     ]),
    ("hc-redemp", "第二部", "我们的救赎（主日 5–31 · 12–85问）", "blue", "✝️",
     "神人中保与真信心 → 使徒信经（父创造护理·子受难复活升天·灵与教会） → 唯独因信称义 → 真道、圣礼与天国钥匙",
     [
         ("hc-g2", "中保、真信心与使徒信经总纲", "主日 5–8", [
             (5, "12–15问", "我们的中保与救主是谁？", "神的公义必须得满足", [
                 ("满足与不能", "神公义必须得满足；我们天天加增罪债，任何受造物也不能代赎或承受神永怒"),
                 ("真人真神", "中保必须是真人（真实完全公义）又是真神（比一切受造物更有能力）"),
             ]),
             (6, "16–19问", "身为完全之神和完全之人的中保", "神人二性", [
                 ("二性必要", "人性满足公义代罪人补偿；神性承担神怒并为我们取得恢复公义与生命"),
                 ("中保与福音", "中保即主耶稣基督（智慧、公义、圣洁、救赎）；从乐园启示、先知礼仪预表到独生子成就"),
             ]),
             (7, "20–23问", "真正的信心是确实的知识和坚定的信靠", "信心 · 信条", [
                 ("真信心两翼", "唯借真实信心连于基督者得救；真信心=确实的知识（持定神话语真理）+ 坚定的信靠（圣灵借福音赐确据）"),
                 ("基督徒信条", "相信福音一切应许，总括于《使徒信经》"),
             ]),
             (8, "24–25问", "三位一体神与基督徒的生活", "信条划分 · 三位一体", [
                 ("三部分划分", "圣父与受造 · 圣子与救赎 · 圣灵与成圣"),
                 ("三位一体", "在神的话语里启示：一位真实永恒的神，却有三个不同的位格"),
             ]),
         ]),
         ("hc-g3", "圣父与受造 · 护理之工", "主日 9–10", [
             (9, "26问", "全能的创造主是我信实的父神", "全能的父", [
                 ("创造与关系", "从无中创造万物，用预旨护理托管万有；父因基督作我天父，苦难亦化为于我有益的福分"),
             ]),
             (10, "27–28问", "神的护理与明白它的益处", "护理之工", [
                 ("托管万物", "无所不能、无所不在的能力托管天地万物，丰荒健疾都借天父之手而来"),
                 ("三境两不", "逆境忍耐、顺境感恩、未来扎根神里；绝不与神的爱隔绝、不能被动摇"),
             ]),
         ]),
         ("hc-g4", "圣子与救赎（基督的位格与工作）", "主日 11–19", [
             (11, "29–30问", "唯一的救主，完全的救主", "救主耶稣", [
                 ("名义与两信", "耶稣意为把选民从罪恶里拯救出来，除祂以外不能从他人得救；唯真信心在祂里面得完全救恩"),
             ]),
             (12, "31–32问", "基督的三个职分与基督徒职分观", "基督 · 受膏者", [
                 ("三重职分", "父所立、灵所膏：先知（启示救赎奥秘）、祭司（献身救赎并代求）、君王（借道与灵管理保守）"),
                 ("基督徒两心", "借信心作肢体有份受膏、承认主名献活祭；存自由好良心今生抗罪、永世作王"),
             ]),
             (13, "33–34问", "神的独生子与神的养子 · 主的救恩与顺从", "神的独生子", [
                 ("独生与养子", "基督是神永恒本来的儿子；我们靠恩典借基督被收纳为神儿女"),
                 ("我们的主", "不用金银，乃用宝血把我们从罪恶魔鬼权势买赎归属祂为产业"),
             ]),
             (14, "35–36问", "基督由童贞女而生带来的益处", "道成肉身", [
                 ("真神取人性", "神永恒之子借圣灵运行由马利亚取真实人性成为大卫后裔，只是没有罪"),
                 ("两洁除罪", "中保以纯洁与完全圣洁在神面前遮盖除掉我在罪中成胎的罪"),
             ]),
             (15, "37–39问", "基督的苦难与我们的救恩", "基督为选民受难", [
                 ("受难与十架", "担当神对人类罪恶的忿怒，成唯一赎罪祭取得恩典公义永生；钉十架确知我的咒诅担在祂身上"),
             ]),
             (16, "40–44问", "基督的受死、埋葬与降在阴间", "替罪羔羊", [
                 ("受死与埋葬", "基督的死是唯一赎罪之法；信徒的死不再是偿罪债，乃是罪行终止、进入永生通道"),
                 ("降在阴间", "在十架与灵魂所受地狱般苦楚中救我脱离地狱惨痛，在极端试炼中得安慰"),
             ]),
             (17, "45问", "复活的事实与其带来的三个恩惠", "复活", [
                 ("三恩惠", "① 战胜死亡、借死为我们取得义 ② 借祂大能得复活的新生命 ③ 将来荣耀复活的确实保证"),
             ]),
             (18, "46–49问", "升天的事实与其带来的三个恩惠", "升天", [
                 ("神人二性", "按人性不在地上、按神性无时无刻不在我们中间，神人二性仍在一格联合"),
                 ("三恩惠", "① 在父面前作代求者 ② 接纳肉体带到天上作凭据 ③ 差圣灵使我们思念上面的事"),
             ]),
             (19, "50–52问", "基督坐在父右边与再来审判的安慰", "父右边 · 再来", [
                 ("教会元首", "彰显祂是教会元首、父借祂管理万有；借圣灵浇灌恩赐、借大能看顾保守"),
                 ("审判安慰", "苦迫中昂首仰望那曾代我受审除去咒诅的主，祂必将仇敌定罪、带选民进入天国"),
             ]),
         ]),
         ("hc-g5", "圣灵、教会、罪得赦免与永生", "主日 20–22", [
             (20, "53问", "圣灵神所赐的安慰", "圣灵", [
                 ("永恒之神", "与圣父圣子同为永恒的神；赐真信心、使有份基督恩惠、得安慰、同在直到永远"),
             ]),
             (21, "54–56问", "教会、圣徒相通与罪得赦免", "教会 · 圣徒 · 赦罪", [
                 ("圣而公教会", "神儿子借圣灵和话语为自己召聚、维护、存留一个教会，我永远归属此生命肢体"),
                 ("相通与赦罪", "信徒与基督及彼此相通甘心彼此服事；因基督功劳神不记念我的罪与败坏本性，赐基督义不再定罪"),
             ]),
             (22, "57–58问", "死后的安慰与活着的安慰", "身体复活 · 永生", [
                 ("复活与永生", "灵魂立刻到元首那里，身体将来复活与灵魂联合像基督荣耀身体；今生心里已体会永恒快乐，此后得完全福乐"),
             ]),
         ]),
         ("hc-g6", "唯独信心称义与善行", "主日 23–24", [
             (23, "59–61问", "人在告白使徒信经时得到的益处", "唯独信心", [
                 ("因信称义", "单出神恩非我功德，神将基督完全救赎、公义、圣洁赐我，好像从未犯过罪；唯独借信心领受，非信心本身功德"),
             ]),
             (24, "62–64问", "善行是信仰的果子", "善行", [
                 ("非功德乃果子", "审判台前站得住的义须绝对完全，最好的善行仍沾污；奖赏乃出恩典，真信心连于基督必结感恩之果"),
             ]),
         ]),
         ("hc-g7", "真道、圣礼与天国钥匙", "主日 25–31", [
             (25, "65–68问", "福音传讲引发信心与圣礼印记", "圣礼", [
                 ("信心与两礼", "圣灵借福音传讲生发信心，借圣礼运用印证信心；神设洗礼与圣餐为可见圣洁标志与印记，全靠基督十架一次牺牲"),
             ]),
             (26, "69–71问", "靠基督宝血和圣灵得洗净的洗礼", "洗礼", [
                 ("血灵洗净", "如水洗身体污秽，基督宝血使罪得赦免、圣灵更新成圣；圣经称洗礼为重生的洗与除罪的洗"),
             ]),
             (27, "72–74问", "对洗礼的三种误解与婴儿洗", "水洗 · 洗礼 · 婴儿洗", [
                 ("非水除罪", "唯有耶稣的血和圣灵能洗净罪"),
                 ("婴孩受洗", "信徒婴孩与成人同属神圣约与教会，以新约洗礼代替旧约割礼作约的表记"),
             ]),
             (28, "75–77问", "让人纪念和期待的圣餐", "圣餐", [
                 ("吃喝与喂养", "饼擘开杯递给如眼见主身受死流血；借信心领受苦难与死，借圣灵与基督骨肉相连，喂养灵魂直到永生"),
             ]),
             (29, "78–79问", "使人与基督联合的圣餐", "饼和酒", [
                 ("本质与担保", "饼酒未变为肉血，乃圣礼表记与保证；借圣灵担保我们真正有份基督身体和血及其苦难顺服"),
             ]),
             (30, "80–82问", "圣餐不是祭坛而是餐桌", "圣餐与弥撒", [
                 ("区别与对象", "圣餐证明基督一次献祭罪全赦，弥撒否认一次献祭属偶像崇拜；为真正厌罪信靠渴慕长进者设，不信不虔者借教会劝惩拦阻"),
             ]),
             (31, "83–85问", "天国的两个钥匙", "天国的钥匙", [
                 ("宣讲与惩戒", "① 福音宣讲：向信徒开放、向不信者关闭 ② 教会惩戒：劝戒不悔改者暂禁圣餐并除名，若真诚悔改则重新接纳"),
             ]),
         ]),
     ]),
    ("hc-grat", "第三部", "关于我们的感谢（主日 32–52 · 86–129问）", "emerald", "🙏",
     "归正与治死旧人活出新人 → 立约十诫（主日 34–44） → 祷告是感恩最重要部分（主日 45–52）",
     [
         ("hc-g8", "感恩生活与归正", "主日 32–33", [
             (32, "86–87问", "靠恩典恢复的神的形像与善行", "归正仍需善行", [
                 ("三因", "借行为存心感恩赞美神、凭信心果子确知己信、吸引他人归向基督；继续活在罪恶未转回者不能承受神国"),
             ]),
             (33, "88–91问", "真正的悔改与真实的善行", "归正", [
                 ("治死与活出", "治死旧人（为罪忧伤痛悔、恨恶远离）+ 活出新人（在基督里真喜乐、乐意顺神行善）"),
                 ("善行标准", "唯按真实信心、照神律法、为荣耀神而行（非照自己意见或人命令）"),
             ]),
         ]),
         ("hc-g9", "立约的十条诫命（出 20 · 申 5）", "主日 34–44", [
             (34, "92–95问", "立约十诫与第一诫：礼拜的对象", "神的律法 · 第一诫", [
                 ("两块法版", "出 20、申 5 十诫分对神责任与对邻舍责任；第一诫避偶像巫术、认识独一真神、全心爱祂信靠敬畏，远离一切偶像崇拜"),
             ]),
             (35, "96–98问", "第二诫：礼拜的方法", "第二条诫命", [
                 ("不可雕刻像", "不可雕刻偶像或用圣经以外方式敬拜；教会不许摆偶像，乃借活道传讲教导"),
             ]),
             (36, "99–100问", "第三诫：妄称神名与以灵和真理礼拜", "第三条诫命", [
                 ("尊崇圣名", "不可咒骂、假誓、鲁莽起誓，不可缄默纵容；以敬畏恭敬正确信仰告白神名，亵渎神名乃极重之罪"),
             ]),
             (37, "101–102问", "第三诫：礼拜与正当的起誓", "起誓的对象", [
                 ("合法起誓", "法官要求或为维护真理荣神益人时可敬虔指着神名起誓；不可指着圣徒或任何受造物起誓"),
             ]),
             (38, "103问", "第四诫：永远的安息与讲道侍奉（诗 92）", "第四条诫命", [
                 ("两大层面", "① 持守传福音教导职分，主日殷勤聚会、听道、用圣礼、祷告、周济 ② 一生止息作恶让圣灵工作，今生开始永远安息"),
             ]),
             (39, "104问", "第五诫：对有职分之人的顺从与界限", "第五条诫命", [
                 ("孝敬顺服", "对父母及一切尊长表示尊敬、爱心、信实；顺从良善教导指正，容忍他们的软弱"),
             ]),
             (40, "105–107问", "第六诫：杀人与仇恨，生命与爱", "第六条诫命", [
                 ("禁止与爱人", "不可心思想言语行为亲自或假手害人，弃绝报复；神恨恶嫉妒仇恨愤怒，吩咐忍耐和平温柔慈悲爱人如己甚至善待仇敌"),
             ]),
             (41, "108–109问", "第七诫：婚姻的奥秘与正当的婚姻", "第七条诫命", [
                 ("身体灵魂圣洁", "一切不贞洁被神咒诅，无论已婚未婚都当过贞洁生活；身体灵魂皆圣灵殿，禁戒一切不贞行为言语思想欲望"),
             ]),
             (42, "110–111问", "第八诫：禁止贪心与追求邻舍益处", "第八条诫命", [
                 ("禁偷与益人", "禁偷窃抢夺及诡诈天平假货高利贷贪婪浪费；尽力为邻舍益处着想，忠心工作帮助需要的人"),
             ]),
             (43, "112问", "第九诫：救恩与真正的见证", "第九条诫命", [
                 ("爱真理护名誉", "不作假见证、不曲解人话、不轻率论断、避免谎言欺诈；爱真理说诚实话，竭力保护促进邻舍美好名声"),
             ]),
             (44, "113–115问", "第十诫与严格宣讲十诫和神的恩典", "第十条诫命", [
                 ("治心与长进", "不让任何违背神诫命的倾向思想入心，全心恨罪爱义；今生顺服只是小开端，严格宣讲十诫叫我们更识罪求基督义并祈求圣灵成圣"),
             ]),
         ]),
         ("hc-g10", "关于祷告与主祷文", "主日 45–52", [
             (45, "116–119问", "祷告是感恩的最重要部分", "祷告", [
                 ("蒙悦纳三要", "祷告是感恩最重要部分；须从心里只向独一真神按其命令祈求、深知自己所需与愁苦谦卑、确信因基督缘故必蒙应允"),
             ]),
             (46, "120–121问", "主耶稣的祷告生活与天上的父", "我们在天上的父", [
                 ("祷告根基", "操练对神的尊敬与信心——神因基督成我们的父，比肉身父母更不拒绝；「天上」教导不存属世想法、从祂全能支取身心所需"),
             ]),
             (47, "122问", "第一祈求：主让主的名成为圣", "第一个祈求", [
                 ("尊名为圣", "求主使我们正确认识祂，在祂一切作为中尊祂为圣荣耀赞美；引导我们一生思想言语举止绝不叫祂名受亵渎"),
             ]),
             (48, "123问", "第二祈求：圣道和圣灵所统治的神的国", "第二个祈求", [
                 ("神国降临", "求主用话语和圣灵管理我们、保守扩张教会、摧毁魔鬼作为与一切敌对权势诡计，直到神国完全彰显"),
             ]),
             (49, "124问", "第三祈求：在天上和地上成就神的旨意", "第三个祈求", [
                 ("顺服神旨", "求主叫我们和众人舍弃己意、毫无怨言顺服唯一美善旨意，甘心忠实尽呼召本分如同天上天使"),
             ]),
             (50, "125问", "第四祈求：领受主的赐福所必需礼物", "第四个祈求", [
                 ("日用饮食", "求主乐意供应身体一切所需，叫我们知唯独祂是美善源头，若无赐福劳力皆空，单单依靠祂"),
             ]),
             (51, "126问", "第五祈求：赦罪的恩典", "第五个祈求", [
                 ("赦免债欠", "因基督宝血不要将罪愆与败坏归在我们身上；既拥有神恩典确据，便从心里立志饶恕邻舍"),
             ]),
             (52, "127–129问", "第六祈求属灵争战与颂赞确信", "第六个祈求 · 结语", [
                 ("争战与阿们", "软弱面对魔鬼世界肉体三仇敌，求圣灵能力保守坚固得胜；一切皆因祂是全能的王；「阿们」意即这是真的、必要成就"),
             ]),
         ]),
     ]),
]


import re as _re

# ==============================================================================
# 3. FAITHFUL ORIGINAL-LAYOUT VISUAL CHART ENGINE (v5.2)
#    Recreates 09b17 (WSC 3-col) & 07b13 (Heidelberg 4-col) with:
#    - Sage-green section headers, crimson/emerald typography, SVG curly braces
#    - Original multi-color highlighters (yellow/lime/sky/rose/peach/lavender)
#    - Interactive Horizontal SVG Cubic-Bezier Mind-Map Panorama
#    - Animated Theological Flowcharts & Bilateral Dual Alignment
# ==============================================================================

_SVG_BRACE_L = (
    '<svg class="mmb-brace" viewBox="0 0 18 100" preserveAspectRatio="none" aria-hidden="true">'
    '<path class="mmb-bpath" d="M16,2 C7,2 9,46 2,50 C9,54 7,98 16,98" '
    'fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/>'
    '</svg>'
)

_CIRCLED = ['①', '②', '③', '④', '⑤', '⑥', '⑦', '⑧']

# Protect parenthetical Bible refs like （太 22:37-40） or （出 20 · 申 5） from inner span splits
_BIBLE_REF_RE = _re.compile(r'（[^）]*?(?:\d+[:：]\d+|出\s*20|申\s*5|诗\s*92|太\s*\d+|罗\s*\d+|林前|林后|弗\s*\d+|来\s*\d+|创\s*\d+|启\s*\d+)[^）]*?）')

# Multi-color semantic highlight rules modeled directly on 09b17 & 07b13 original charts:
# mh-y: warm yellow (core glory/gospel/comfort), mh-g: lime/mint (divine grace/Trinity/order),
# mh-b: sky/cyan (key doctrinal concepts/truth), mh-p: rose pink (conditions/warnings/sin/prohibitions),
# mh-o: soft peach (action/restoration/means), mh-v: lavender (cross/soul/sacraments/prayer),
# mt-b: cobalt blue text (active divine verbs), mt-r: crimson text (sin/misery/judgment)
_HL_RULES = [
    (_re.compile(r'(荣耀神|唯一准则|福音中|愁苦|救赎|感恩|救主耶稣基督|主耶稣基督|十条诫命|主祷文|阿们|唯独因信称义|恩典之约|生命之约)'), 'mh-y'),
    (_re.compile(r'(从永远所定|美意|荣耀|预定|圣灵的感动|有效的恩召|保守|管理|公义|圣洁|生命|唯一赎罪之法|白白恩典|称义|成圣|得儿子名分|三位一体|独一真神|永生确据|甘心乐意|圣父|圣子|圣灵)'), 'mh-g'),
    (_re.compile(r'(当信的真理|当尽的本分|创造之工|护理之工|道德律|公义要求|真信心|确实的知识|坚定的信靠|神人二性|三重职分|道成肉身|启示|预表|成就|洗礼|圣餐|蒙恩之道|天国钥匙|圣安息日|主日)'), 'mh-b'),
    (_re.compile(r'(以祂为乐|条件|禁止|刑罚|罪恶和愁苦|罪恶|堕落|原罪|本罪|忿怒|咒诅|地狱|偶像|妄称|不可|反禁止|弃绝|悖逆|老我)'), 'mh-p'),
    (_re.compile(r'(取得|恢复|顺服|悔改得生|信靠基督|爱神|爱人如己|试炼中|忍耐|代求|降卑|升高|复活|升天)'), 'mh-o'),
    (_re.compile(r'(十字架|宝血|灵魂|身体|教会|圣徒相通|赦免|祈求|敬拜)'), 'mh-v'),
]

_TOPIC_HL_RE = _re.compile(
    r'(目的|准则|教导|预旨|创造|护理|堕落|罪恶|愁苦|救主|职分|降卑|升高|恩召|称义|儿子名分|成圣|益处|本分|道德律|总纲|序言|诫命|吩咐|禁止|原因|安息日|刑罚|信心|悔改|蒙恩之道|读经|圣礼|洗礼|圣餐|祷告|祈求|结语|阿们|真神|位格|中保|拯救)'
)

def _spaced_title(s):
    """Add gentle visual spacing for short 2–5 char Chinese banner titles like 09b17 ('引 言', '神 的 预 旨')."""
    clean = s.strip()
    if len(clean) <= 5 and all('\u4e00' <= ch <= '\u9fff' for ch in clean):
        return '　'.join(clean)
    return clean

def _hl_topic(text):
    """Apply subtle pale-yellow focus highlight to WSC 主题 column, faithful to 09b17."""
    esc_t = _e(text)
    return _TOPIC_HL_RE.sub(r'<span class="mh-ty">\1</span>', esc_t, count=2)

def _hl_rich(text):
    """Apply original 09b17/07b13 multi-color highlighter shading & arrow/dash formatting while protecting Bible refs."""
    if not text:
        return ''
    # Protect Bible ref spans first
    placeholders = []
    def _stash(m):
        idx = len(placeholders)
        placeholders.append(_e(m.group(0)))
        return f'@@BREF{idx}@@'
    safe = _BIBLE_REF_RE.sub(_stash, str(text))
    out = _e(safe)
    # Apply highlight rules only to plain text segments outside tags
    for pat, cls in _HL_RULES:
        parts = _re.split(r'(<[^>]+>|@@BREF\d+@@)', out)
        in_span = 0
        for i, seg in enumerate(parts):
            if seg.startswith('<span '):
                in_span += 1
            elif seg == '</span>':
                in_span = max(0, in_span - 1)
            elif i % 2 == 0 and seg and in_span == 0:
                parts[i] = pat.sub(f'<span class="{cls}">\\1</span>', seg)
        out = ''.join(parts)
    # Format visual connectors faithful to original charts
    out = out.replace('——', '<span class="mmb-dash">——</span>')
    out = out.replace('→', '<span class="mmb-arr" aria-hidden="true">═══►</span>')
    # Restore protected Bible refs
    for idx, val in enumerate(placeholders):
        out = out.replace(f'@@BREF{idx}@@', val)
    return out


def _render_wsc_overview_cell(branches):
    """Render WSC 概况 cell with authentic SVG curly braces, circled numbers, em-dashes & multi-color highlighters."""
    blocks = []
    for blab, subs in branches:
        clean_subs = [s for s in subs if s]
        use_num = len(clean_subs) >= 3
        lines_html = []
        for idx, sp in enumerate(clean_subs):
            num_badge = f'<span class="mmb-cnum">{_CIRCLED[idx]}</span>' if (use_num and idx < len(_CIRCLED)) else ''
            lines_html.append(f'<div class="mmb-line">{num_badge}<span class="mmb-ltxt">{_hl_rich(sp)}</span></div>')
        if len(clean_subs) >= 2:
            blocks.append(
                f'<div class="mmb-bgroup">'
                f'<span class="mmb-stem">{_e(blab)}</span>'
                f'{_SVG_BRACE_L}'
                f'<div class="mmb-blines">{"".join(lines_html)}</div>'
                f'</div>'
            )
        else:
            single = lines_html[0] if lines_html else ''
            blocks.append(
                f'<div class="mmb-bgroup mmb-bsingle">'
                f'<span class="mmb-stem">{_e(blab)}</span>'
                f'<span class="mmb-dash">——</span>'
                f'<div class="mmb-blines">{single}</div>'
                f'</div>'
            )
    return ''.join(blocks)


def _split_hc_summary(summary):
    """Split a Heidelberg 概况 string into clean visual branch lines like 07b13."""
    s = str(summary).strip()
    # If already has circled numbers ① ② ③, split cleanly on them
    if '①' in s and '②' in s:
        segs = [x.strip() for x in _re.split(r'(?=[①②③④⑤⑥])', s) if x.strip()]
        return segs
    # Otherwise split on Chinese semicolon ；
    if '；' in s:
        return [x.strip() for x in s.split('；') if x.strip()]
    # If long and has arrow →, keep as structured flow or split on commas if 3+ clauses
    if '、' in s and len(s) > 28 and '（' not in s:
        return [x.strip() for x in s.split('、') if x.strip()]
    return [s]


def _render_hc_overview_lines(summary):
    """Render Heidelberg 概况 cell with authentic curly-brace left edge, circled numbers, arrows & highlighters."""
    segs = _split_hc_summary(summary)
    lines = []
    for idx, seg in enumerate(segs):
        # Check if segment starts with circled number
        if seg and seg[0] in _CIRCLED:
            cnum = seg[0]
            rest = seg[1:].strip()
            lines.append(f'<div class="mmb-line"><span class="mmb-cnum">{cnum}</span><span class="mmb-ltxt">{_hl_rich(rest)}</span></div>')
        else:
            lines.append(f'<div class="mmb-line"><span class="mmb-ltxt">{_hl_rich(seg)}</span></div>')
    return (
        f'<div class="mmb-hc-bracewrap">'
        f'{_SVG_BRACE_L}'
        f'<div class="mmb-blines">{"".join(lines)}</div>'
        f'</div>'
    )


def _render_bezier_panorama(uid, root_title, root_sub, branches_data, target_kind):
    """Render a crisp interactive horizontal SVG cubic-Bezier panorama mind map!
    branches_data: list of (part_id, part_badge, part_title, color_key, icon, [(item_id, label, range_txt, jump_href)])
    Clicking any leaf node switches directly to that chart in View 1!
    """
    col_hex = {
        'gold': '#c98a18', 'blue': '#2563eb', 'emerald': '#15803d',
        'rose': '#dc2626', 'violet': '#7c3aed', 'teal': '#0d9488', 'amber': '#d97706',
    }
    # Compute clean vertical coordinates for all leaf nodes
    row_h = 34
    group_gap = 18
    top_pad = 24
    y_cur = top_pad
    layout_parts = []
    for pid, badge, title, col, icon, items in branches_data:
        y_start = y_cur
        item_ys = []
        for it in items:
            item_ys.append((y_cur + row_h / 2, it))
            y_cur += row_h
        y_end = y_cur - row_h
        y_mid = (y_start + y_end) / 2 + row_h / 2 if items else y_cur
        layout_parts.append((pid, badge, title, col, icon, y_mid, item_ys))
        y_cur += group_gap

    total_h = max(360, int(y_cur + 16))
    w = 980
    x_root = 18
    w_root = 188
    x_p = 286
    w_p = 210
    x_leaf = 582
    w_leaf = 378
    y_root = total_h / 2

    svg_paths = []
    svg_nodes = []

    # Root node
    svg_nodes.append(
        f'<g class="mmb-pan-root">'
        f'<rect x="{x_root}" y="{y_root - 34:.1f}" width="{w_root}" height="68" rx="14" class="mmb-pr-rect"/>'
        f'<text x="{x_root + w_root/2:.1f}" y="{y_root - 6:.1f}" text-anchor="middle" class="mmb-pr-title">{_e(root_title)}</text>'
        f'<text x="{x_root + w_root/2:.1f}" y="{y_root + 16:.1f}" text-anchor="middle" class="mmb-pr-sub">{_e(root_sub)}</text>'
        f'</g>'
    )

    for pid, badge, title, col, icon, y_mid, item_ys in layout_parts:
        c = col_hex.get(col, '#2563eb')
        # Cubic Bezier from root right-center to part left-center
        x1, y1 = x_root + w_root, y_root
        x2, y2 = x_p, y_mid
        cx1, cx2 = x1 + (x2 - x1) * 0.48, x2 - (x2 - x1) * 0.48
        svg_paths.append(
            f'<path class="mmb-pan-curve mmb-c-{col}" d="M{x1:.1f},{y1:.1f} C{cx1:.1f},{y1:.1f} {cx2:.1f},{y2:.1f} {x2:.1f},{y2:.1f}" '
            f'fill="none" stroke="{c}" stroke-width="2.6" stroke-linecap="round"/>'
        )
        short_t = title.split('（')[0]
        svg_nodes.append(
            f'<g class="mmb-pan-part mmb-c-{col}" data-jump-part="{pid}">'
            f'<rect x="{x_p}" y="{y_mid - 20:.1f}" width="{w_p}" height="40" rx="11" class="mmb-pp-rect" stroke="{c}"/>'
            f'<text x="{x_p + 12}" y="{y_mid - 3:.1f}" class="mmb-pp-badge" fill="{c}">{_e(badge)}</text>'
            f'<text x="{x_p + 12}" y="{y_mid + 13:.1f}" class="mmb-pp-title">{_e(short_t[:13])}</text>'
            f'</g>'
        )
        for iy, (item_id, label, rng, href) in item_ys:
            lx1, ly1 = x_p + w_p, y_mid
            lx2, ly2 = x_leaf, iy
            lcx1, lcx2 = lx1 + (lx2 - lx1) * 0.46, lx2 - (lx2 - lx1) * 0.46
            svg_paths.append(
                f'<path class="mmb-pan-subcurve mmb-c-{col}" d="M{lx1:.1f},{ly1:.1f} C{lcx1:.1f},{ly1:.1f} {lcx2:.1f},{ly2:.1f} {lx2:.1f},{ly2:.1f}" '
                f'fill="none" stroke="{c}" stroke-width="1.6" stroke-opacity="0.72"/>'
            )
            lbl_cut = label if len(label) <= 18 else label[:17] + '…'
            svg_nodes.append(
                f'<g class="mmb-pan-leaf mmb-c-{col}" data-open-sheet="{_e(item_id)}" tabindex="0" role="button" aria-label="查看 {_e(label)} 原版导图">'
                f'<rect x="{x_leaf}" y="{iy - 13:.1f}" width="{w_leaf}" height="26" rx="7" class="mmb-pl-rect" stroke="{c}"/>'
                f'<rect x="{x_leaf}" y="{iy - 13:.1f}" width="5" height="26" rx="2.5" fill="{c}"/>'
                f'<text x="{x_leaf + 14}" y="{iy + 4.5:.1f}" class="mmb-pl-lbl">{_e(lbl_cut)}</text>'
                f'<text x="{x_leaf + w_leaf - 10}" y="{iy + 4.5:.1f}" text-anchor="end" class="mmb-pl-rng" fill="{c}">{_e(rng)}</text>'
                f'</g>'
            )

    return (
        f'<div class="mmb-pan-hint">🖱️ 点击右侧任意彩色分支节点，即可一键切换到该专题的「原版排版导图」；窄屏可左右滑动浏览完整横向导图</div>'
        f'<div class="mmb-stage mmb-pan-stage">'
        f'<svg class="mmb-pan-svg" viewBox="0 0 {w} {total_h}" width="{w}" height="{total_h}" role="img" aria-label="{_e(root_title)} 横向全景思维导图">'
        f'<g class="mmb-pan-paths">{"".join(svg_paths)}</g>'
        f'<g class="mmb-pan-nodes">{"".join(svg_nodes)}</g>'
        f'</svg>'
        f'</div>'
    )


def _render_flow_svg(nodes, color_map):
    """Render an animated responsive SVG horizontal/wrapping theological flowchart."""
    steps = []
    total = len(nodes)
    for idx, (badge, title, sub, col, icon, href) in enumerate(nodes):
        arrow = ''
        if idx < total - 1:
            arrow = '''<div class="mmx-farrow" aria-hidden="true"><svg viewBox="0 0 44 20" width="44" height="20"><path class="mmx-fpath" d="M2,10 C14,10 26,10 38,10" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/><path d="M33,5 L40,10 L33,15" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg></div>'''
        tag_open = f'<a class="mmx-fnode mmx-c-{col}" href="{href}">' if href else f'<div class="mmx-fnode mmx-c-{col}">'
        tag_close = '</a>' if href else '</div>'
        steps.append(
            f'{tag_open}'
            f'<div class="mmx-fhead"><span class="mmx-ficon">{icon}</span><span class="mmx-fbadge">{_e(badge)}</span></div>'
            f'<div class="mmx-ftitle">{_e(title)}</div>'
            f'<div class="mmx-fsub">{_e(sub)}</div>'
            f'{tag_close}{arrow}'
        )
    return f'<div class="mmx-flow-track">{"".join(steps)}</div>'


def wsc_mindmap_section(link_prefix=''):
    """v5.2 Definitive WSC Mind Map Studio (faithful 09b17 layout + horizontal Bezier panorama + 8-stage flowchart)."""
    uid = "wsc-kb"
    # Part filter pills
    part_pills = ['<button type="button" class="mmx-pill on" data-part="all">全部 31 专题（107问）</button>']
    for pid, badge, title, col, icon, _, secs in WSC_PARTS:
        part_pills.append(f'<button type="button" class="mmx-pill mmx-c-{col}" data-part="{pid}">{icon} {_e(badge)} · {_e(title.split("（")[0])}</button>')

    # Build 31 faithful 09b17 sheets + selector pills + panorama data
    topic_pills = []
    sheets_html = []
    pan_branches = []
    sheet_idx = 0
    for pid, badge, title, col, icon, flow_sum, secs in WSC_PARTS:
        pan_items = []
        for sid, stitle, qrng, aq, ssum, items in secs:
            is_first = (sheet_idx == 0)
            on_cls = ' on' if is_first else ''
            topic_pills.append(
                f'<button type="button" class="mmb-tpill mmx-c-{col}{on_cls}" data-sheet="{sid}" data-part="{pid}" title="{_e(stitle)}（{_e(qrng)}）">'
                f'<span class="mmb-tprng">{_e(qrng.replace("问",""))}</span>{_e(stitle.split("：")[0])}</button>'
            )
            pan_items.append((sid, stitle, qrng, f"{link_prefix}#q{aq}"))

            rows_html = []
            for qno, qtopic, branches in items:
                ov_html = _render_wsc_overview_cell(branches)
                rows_html.append(
                    f'<tr>'
                    f'<td class="mmb-col-q"><a class="mmb-qnum" href="{link_prefix}#q{qno}" title="跳转到第{qno}问原文">{qno}</a></td>'
                    f'<td class="mmb-col-t"><div class="mmb-topic">{_hl_topic(qtopic)}</div></td>'
                    f'<td class="mmb-col-o">{ov_html}</td>'
                    f'</tr>'
                )
            sheets_html.append(
                f'<article class="mmb-sheet mmb-wsc-sheet{on_cls}" data-sheet="{sid}" data-part="{pid}" data-idx="{sheet_idx}">'
                f'<div class="mmb-banner mmb-banner-sage">'
                f'<span class="mmb-btag">{icon} {_e(badge)} · {_e(qrng)}</span>'
                f'<h4 class="mmb-btitle">{_e(_spaced_title(stitle.split("：")[0]))}</h4>'
                f'<span class="mmb-bsum">{_e(ssum)}</span>'
                f'</div>'
                f'<div class="mmb-stage">'
                f'<table class="mmb-tbl mmb-wsc-tbl">'
                f'<thead><tr><th class="mmb-th-q">问</th><th class="mmb-th-t">主　题</th><th class="mmb-th-o">概　况</th></tr></thead>'
                f'<tbody>{"".join(rows_html)}</tbody>'
                f'</table>'
                f'</div>'
                f'</article>'
            )
            sheet_idx += 1
        pan_branches.append((pid, badge, title, col, icon, pan_items))

    # Panorama view
    pan_html = _render_bezier_panorama(uid, "《西敏小要理问答》", "107问 · 31专题全景", pan_branches, "wsc")

    # Flowchart view
    flow_nodes = [
        ("1–3问", "引言与准则", "荣耀神、以祂为乐；唯独圣经为准则", "gold", "🎯", f"{link_prefix}#q1"),
        ("4–12问", "神、预旨、创造与护理", "三一真神 → 永恒预旨 → 六日创造 → 生命之约", "blue", "✨", f"{link_prefix}#q4"),
        ("13–19问", "堕落与罪恶愁苦", "始祖吃禁果 → 世人同堕落 → 罪债·原罪·本罪·神怒", "rose", "💔", f"{link_prefix}#q13"),
        ("20–28问", "恩典之约与中保基督", "神人二性 → 先知/祭司/君王 → 降卑与升高", "blue", "✝️", f"{link_prefix}#q20"),
        ("29–38问", "圣灵施行与永生益处", "有效恩召 → 称义·嗣子·成圣 → 死后入荣耀与复活", "teal", "🌱", f"{link_prefix}#q29"),
        ("39–81问", "道德律与十条诫命", "爱神爱人总纲 → 第一至第十诫（吩咐与禁止）", "emerald", "📜", f"{link_prefix}#q39"),
        ("82–88问", "律法刑罚与得救之法", "人不能守全 → 信靠基督 + 悔改得生 + 外在蒙恩之道", "amber", "⚖️", f"{link_prefix}#q82"),
        ("89–107问", "圣经·圣礼·主祷文", "读听行圣道 → 洗礼与圣餐 → 主祷文六祈求与阿们", "violet", "🙏", f"{link_prefix}#q89"),
    ]
    flow_sub_cards = []
    for pid, badge, title, col, icon, flow_sum, secs in WSC_PARTS:
        sec_chips = ''.join(
            f'<a class="mmx-schip mmx-c-{col}" href="{link_prefix}#q{aq}"><b>{_e(stitle)}</b><span>{_e(qrng)}</span></a>'
            for sid, stitle, qrng, aq, ssum, items in secs
        )
        flow_sub_cards.append(
            f'<div class="mmx-fgroup mmx-c-{col}" data-part="{pid}">'
            f'<div class="mmx-fghead"><span>{icon} {_e(badge)} · {_e(title)}</span></div>'
            f'<div class="mmx-fchips">{sec_chips}</div>'
            f'</div>'
        )
    flow_html = (
        '<div class="mmx-flow-wrap">'
        '<div class="mmx-flow-cap">🌊 《威斯敏斯特小要理问答》八阶救赎与本分流程图（点击任意节点直达对应问答）</div>'
        + _render_flow_svg(flow_nodes, {})
        + '<div class="mmx-fgroups">' + ''.join(flow_sub_cards) + '</div>'
        + '</div>'
    )

    return f'''<div class="mmx mmb rv" id="mmx-{uid}" data-mmx="{uid}" data-mode="single">
  <div class="mmb-dochead">
    <div class="mmb-doctitle">《威斯敏斯德小要理问答》主题 · 概况</div>
    <div class="mmb-docsub">终极精修一版（整合 09b15/09b16/09b17 · 保留原版绿标三栏括号色块排版 · 点击红字问号直达正文 · 经文均可弹窗）</div>
  </div>
  <div class="mmx-bar">
    <div class="mmx-views" role="tablist" aria-label="思维导图视图切换">
      <button type="button" class="mmx-vbtn on" data-view="board" role="tab" aria-selected="true">📋 原版排版导图</button>
      <button type="button" class="mmx-vbtn" data-view="panorama" role="tab" aria-selected="false">🌳 横向全景导图</button>
      <button type="button" class="mmx-vbtn" data-view="flow" role="tab" aria-selected="false">🌊 八阶流程图</button>
    </div>
    <div class="mmx-acts">
      <button type="button" class="mmx-abtn" data-nav="prev" title="上一张专题导图">◀ 上一图</button>
      <span class="mmb-counter" data-counter>1 / {sheet_idx}</span>
      <button type="button" class="mmx-abtn" data-nav="next" title="下一张专题导图">下一图 ▶</button>
      <button type="button" class="mmx-abtn mmb-tile-btn" data-act="toggle-tile" aria-pressed="false">📚 全部平铺</button>
    </div>
  </div>
  <div class="mmx-pills" role="group" aria-label="按板块筛选">{"".join(part_pills)}</div>
  <div class="mmx-pane on" data-pane="board">
    <div class="mmb-tpills" role="group" aria-label="选择专题导图">{"".join(topic_pills)}</div>
    <div class="mmb-mobile-hint">↔ 窄屏可左右轻滑查看完整三栏大括号导图，点击红字问号直达下方原文</div>
    <div class="mmb-sheets">{"".join(sheets_html)}</div>
  </div>
  <div class="mmx-pane" data-pane="panorama">{pan_html}</div>
  <div class="mmx-pane" data-pane="flow">{flow_html}</div>
</div>'''


def hc_mindmap_section(link_prefix=''):
    """v5.2 Definitive Heidelberg Catechism Mind Map Studio (faithful 07b13 4-col layout + Bezier panorama + flowchart)."""
    uid = "hc-kb"
    part_pills = ['<button type="button" class="mmx-pill on" data-part="all">全部 52 主日（129问）</button>']
    for pid, badge, title, col, icon, _, groups in HC_PARTS:
        part_pills.append(f'<button type="button" class="mmx-pill mmx-c-{col}" data-part="{pid}">{icon} {_e(badge)} · {_e(title.split("（")[0])}</button>')

    ld_pills = []
    sheets_html = []
    pan_branches = []
    sheet_idx = 0
    for pid, badge, title, col, icon, flow_sum, groups in HC_PARTS:
        pan_items = []
        for gid, gtitle, ldrng, lds in groups:
            first_ld_id = f"hc-ld{lds[0][0]}" if lds else gid
            pan_items.append((first_ld_id, gtitle, ldrng, f"{link_prefix}#ld{lds[0][0]}"))
            for ld_no, qrng, otitle, theme_t, pts in lds:
                sid = f"hc-ld{ld_no}"
                is_first = (sheet_idx == 0)
                on_cls = ' on' if is_first else ''
                ld_pills.append(
                    f'<button type="button" class="mmb-tpill mmb-ldpill mmx-c-{col}{on_cls}" data-sheet="{sid}" data-part="{pid}" title="主日 {ld_no} · {_e(theme_t)}（{_e(qrng)}）">'
                    f'<span class="mmb-tprng">主日{ld_no}</span>{_e(theme_t[:6])}</button>'
                )
                # Build authentic 4-column 07b13 table rows (rowspan on 主日 and 主题 across all 要点!)
                n_pts = max(1, len(pts))
                pt_rows = []
                for p_idx, (kp, sm) in enumerate(pts):
                    lead_cells = ''
                    if p_idx == 0:
                        lead_cells = (
                            f'<td class="mmb-hc-ld" rowspan="{n_pts}">'
                            f'<a class="mmb-ldnum" href="{link_prefix}#ld{ld_no}" data-open-ld="ld{ld_no}" title="展开并跳转到主日 {ld_no} 逐字原文">'
                            f'<b>{ld_no}</b><span>{_e(qrng)}</span></a>'
                            f'</td>'
                            f'<td class="mmb-hc-theme" rowspan="{n_pts}">'
                            f'<div class="mmb-hct-main">{_e(theme_t)}</div>'
                            f'<div class="mmb-hct-sub">{_e(otitle)}</div>'
                            f'</td>'
                        )
                    pt_rows.append(
                        f'<tr>{lead_cells}'
                        f'<td class="mmb-hc-kp"><span class="mmb-kp-txt">({p_idx + 1}) {_e(kp)}</span></td>'
                        f'<td class="mmb-hc-ov">{_render_hc_overview_lines(sm)}</td>'
                        f'</tr>'
                    )
                sheets_html.append(
                    f'<article class="mmb-sheet mmb-hc-sheet{on_cls}" data-sheet="{sid}" data-part="{pid}" data-idx="{sheet_idx}">'
                    f'<div class="mmb-banner mmb-banner-hc mmx-c-{col}">'
                    f'<span class="mmb-btag">{icon} {_e(badge)} · {_e(gtitle)}（{_e(ldrng)}）</span>'
                    f'<h4 class="mmb-btitle">主日 {ld_no} · {_e(theme_t)}</h4>'
                    f'<a class="mmb-jump-orig" href="{link_prefix}#ld{ld_no}" data-open-ld="ld{ld_no}">跳转主日 {ld_no} 原文 ↓</a>'
                    f'</div>'
                    f'<div class="mmb-stage">'
                    f'<table class="mmb-tbl mmb-hc-tbl">'
                    f'<thead><tr><th class="mmb-th-ld">主日</th><th class="mmb-th-ht">主　题</th><th class="mmb-th-kp">要　点</th><th class="mmb-th-o">概　况</th></tr></thead>'
                    f'<tbody>{"".join(pt_rows)}</tbody>'
                    f'</table>'
                    f'</div>'
                    f'</article>'
                )
                sheet_idx += 1
        pan_branches.append((pid, badge, title, col, icon, pan_items))

    pan_html = _render_bezier_panorama(uid, "《海德堡要理问答》", "52主日 · 129问全景", pan_branches, "hc")

    flow_nodes = [
        ("主日 1", "唯一的安慰", "生死属基督、三一保守；必须知道三件事", "gold", "🕊️", f"{link_prefix}#ld1"),
        ("主日 2–4", "一、罪恶与愁苦", "从律法知罪 → 始祖堕落败坏 → 神公义刑罚", "rose", "💔", f"{link_prefix}#ld2"),
        ("主日 5–8", "中保与真信心", "真人真神中保 → 确实知识与坚定信靠 → 使徒信经", "blue", "✝️", f"{link_prefix}#ld5"),
        ("主日 9–22", "使徒信经三部", "父创造护理 → 子受难复活升天 → 灵与教会永生", "blue", "🛡️", f"{link_prefix}#ld9"),
        ("主日 23–31", "称义·圣礼·钥匙", "唯独因信称义 → 洗礼与圣餐印证 → 真道与惩戒", "teal", "🔑", f"{link_prefix}#ld23"),
        ("主日 32–44", "二、感恩与十诫", "治死旧人活出新人 → 立约十诫作感恩生活准则", "emerald", "📜", f"{link_prefix}#ld32"),
        ("主日 45–52", "三、感恩与主祷文", "祷告为感恩核心 → 天父、六祈求与颂赞「阿们」", "amber", "🙏", f"{link_prefix}#ld45"),
    ]
    flow_groups = []
    for pid, badge, title, col, icon, _, groups in HC_PARTS:
        chips = ''.join(
            f'<a class="mmx-schip mmx-c-{col}" href="{link_prefix}#ld{lds[0][0]}" data-open-ld="ld{lds[0][0]}"><b>{_e(gtitle)}</b><span>{_e(ldrng)}</span></a>'
            for gid, gtitle, ldrng, lds in groups
        )
        flow_groups.append(
            f'<div class="mmx-fgroup mmx-c-{col}" data-part="{pid}">'
            f'<div class="mmx-fghead"><span>{icon} {_e(badge)} · {_e(title)}</span></div>'
            f'<div class="mmx-fchips">{chips}</div>'
            f'</div>'
        )
    flow_html = (
        '<div class="mmx-flow-wrap">'
        '<div class="mmx-flow-cap">🌊 《海德堡要理问答》三部救赎与感恩流程图（点击任意节点直达并展开对应主日原文）</div>'
        + _render_flow_svg(flow_nodes, {})
        + '<div class="mmx-fgroups">' + ''.join(flow_groups) + '</div>'
        + '</div>'
    )

    return f'''<div class="mmx mmb rv" id="mmx-{uid}" data-mmx="{uid}" data-mode="single">
  <div class="mmb-dochead">
    <div class="mmb-doctitle">《海德堡要理问答》主日 1—52 主题 · 要点 · 概况</div>
    <div class="mmb-docsub">终极精修一版（整合 07b12/07b13 · 保留原版红题绿点四栏大括号色块排版 · 点击主日自动展开下方逐字原文）</div>
  </div>
  <div class="mmx-bar">
    <div class="mmx-views" role="tablist" aria-label="海德堡思维导图视图切换">
      <button type="button" class="mmx-vbtn on" data-view="board" role="tab" aria-selected="true">📋 原版排版导图</button>
      <button type="button" class="mmx-vbtn" data-view="panorama" role="tab" aria-selected="false">🌳 横向全景导图</button>
      <button type="button" class="mmx-vbtn" data-view="flow" role="tab" aria-selected="false">🌊 三部流程图</button>
    </div>
    <div class="mmx-acts">
      <button type="button" class="mmx-abtn" data-nav="prev" title="上一主日导图">◀ 上一主日</button>
      <span class="mmb-counter" data-counter>1 / {sheet_idx}</span>
      <button type="button" class="mmx-abtn" data-nav="next" title="下一主日导图">下一主日 ▶</button>
      <button type="button" class="mmx-abtn mmb-tile-btn" data-act="toggle-tile" aria-pressed="false">📚 平铺本组</button>
    </div>
  </div>
  <div class="mmx-pills" role="group" aria-label="按海德堡三部筛选">{"".join(part_pills)}</div>
  <div class="mmx-pane on" data-pane="board">
    <div class="mmb-tpills mmb-ldpills" role="group" aria-label="选择主日导图">{"".join(ld_pills)}</div>
    <div class="mmb-mobile-hint">↔ 窄屏可左右轻滑查看完整四栏大括号导图，点击主日编号自动展开下方逐字原文</div>
    <div class="mmb-sheets">{"".join(sheets_html)}</div>
  </div>
  <div class="mmx-pane" data-pane="panorama">{pan_html}</div>
  <div class="mmx-pane" data-pane="flow">{flow_html}</div>
</div>'''


def dual_catechism_mindmap():
    """v5.2 Faithful Visual Dual Alignment Board: WSC (107 Qs) x Heidelberg (52 LDs) for compare.html."""
    rows = [
        ("起笔与总纲", "gold", "🎯",
         "第 1–3 问", "index.html#q1", "人生首要目的：荣耀神、永远以祂为乐 → 唯独圣经为唯一准则 → 当信的真理 + 当尽的本分",
         "主日 1（1–2问）", "creeds.html#ld1", "生死间唯一的安慰：属于信实救主耶稣基督（三一保守） → 必须知道三件事：愁苦 · 救赎 · 感恩",
         "西敏从「神学客观目标」起笔，海德堡从「信徒主观安慰」起笔，殊途同归于三一真神"),
        ("罪恶与愁苦", "rose", "💔",
         "第 13–19 问", "index.html#q13", "始祖违生命之约吃禁果 → 世人在亚当里同堕落 → 罪恶（罪债·原罪·本罪）与愁苦（神怒·死亡·地狱）",
         "主日 2–4（3–11问）", "creeds.html#ld2", "从律法知愁苦（爱神爱人） → 败坏源自始祖、唯圣灵重生 → 神公义厌恶原罪本罪必施刑罚",
         "同认全然败坏与归算罪责；西敏嵌在「创造—生命之约」历史线，海德堡直接以律法镜子照出愁苦"),
        ("中保与基督位格", "blue", "✝️",
         "第 20–28 问", "index.html#q20", "永恒拣选设恩典之约 → 神人二性唯一救主 → 先知·祭司·君王三重职分 → 降卑四步与升高四步",
         "主日 5–19（12–52问）", "creeds.html#ld5", "满足神公义须真人真神中保 → 借《使徒信经》逐句展开圣父创造护理、圣子受膏受难复活升天再来",
         "基督论完全一致；海德堡沿《使徒信经》逐条牧养安慰，西敏以圣约与三重职分高度凝练"),
        ("圣灵施行与称义", "teal", "🌱",
         "第 29–38 问", "index.html#q29", "圣灵借有效恩召使我们与基督联合 → 今生三益（称义·得儿子名分·成圣）与五福 → 死后荣耀与复活",
         "主日 20–24（53–64问）", "creeds.html#ld20", "圣灵赐真信心使我分享基督 → 唯独因信称义（基督补赎与义归算于我） → 善功非功劳乃感恩果子",
         "同守唯独因信称义与圣灵联合；西敏单列「得儿子名分」与今生五福，海德堡特重称义的确据安慰"),
        ("圣道与圣礼（蒙恩之道）", "violet", "🍞",
         "第 85–97 问", "index.html#q85", "逃避神怒三法（信靠·悔改·蒙恩之道） → 圣道读听行 → 洗礼与圣餐（属灵临在、凭信心领受）",
         "主日 25–31（65–85问）", "creeds.html#ld25", "圣灵借传扬福音生发信心、借洗礼圣餐印证应许 → 属灵联合（驳变质/合质说） → 天国钥匙（真道与惩戒）",
         "同持改革宗属灵临在圣餐观与婴儿洗礼；海德堡在圣礼后紧接「天国钥匙」论教会纪律"),
        ("十条诫命与成圣", "emerald", "📜",
         "第 39–84 问", "index.html#q39", "道德律与十诫（每诫分条文·吩咐·禁止·原因） → 律法刑罚与逃避神怒之法",
         "主日 32–44（86–115问）", "creeds.html#ld32", "归正（治死旧人·活出新人） → 立约十诫作感恩生活准则（出 20 · 申 5）",
         "同为第三功用「感恩与成圣准则」，西敏逻辑细密、海德堡牧养温暖"),
        ("祷告与主祷文", "amber", "🙏",
         "第 98–107 问", "index.html#q98", "祷告三要素 → 主祷文序言、六祈求与颂赞结语「阿们」",
         "主日 45–52（116–129问）", "creeds.html#ld45", "祷告为感恩最重要部分 → 天上的父、六祈求、属灵争战与「阿们」",
         "两份问答皆以主祷文收尾，将教义与生活最终归入向父神的敬拜祈祷"),
    ]
    tr_html = []
    for stage, col, icon, wsc_r, wsc_u, wsc_t, hc_r, hc_u, hc_t, syn in rows:
        tr_html.append(
            f'<tr class="mmx-c-{col}">'
            f'<td class="mmb-d-stage"><span class="mmb-d-ic">{icon}</span><b>{_e(stage)}</b></td>'
            f'<td class="mmb-d-cell"><a class="mmb-d-badge mmb-d-wsc" href="{wsc_u}">📙 小要理 · {_e(wsc_r)} ↗</a><div class="mmb-d-txt">{_hl_rich(wsc_t)}</div></td>'
            f'<td class="mmb-d-cell"><a class="mmb-d-badge mmb-d-hc" href="{hc_u}">📗 海德堡 · {_e(hc_r)} ↗</a><div class="mmb-d-txt">{_hl_rich(hc_t)}</div></td>'
            f'<td class="mmb-d-syn">{_hl_rich(syn)}</td>'
            f'</tr>'
        )
    return (
        '<div class="mmx mmb mmb-dual rv">'
        '<div class="mmb-dochead">'
        '<div class="mmb-doctitle">《西敏小要理问答》×《海德堡要理问答》七阶结构对照导图</div>'
        '<div class="mmb-docsub">保留原版三栏色块与高亮排版 · 点击任一彩色徽章直达对应原文问答</div>'
        '</div>'
        '<div class="mmb-mobile-hint">↔ 窄屏可左右轻滑查看完整四栏双问答对照导图</div>'
        '<div class="mmb-stage">'
        '<table class="mmb-tbl mmb-dual-tbl">'
        '<thead><tr><th class="mmb-th-d1">神学阶段</th><th class="mmb-th-d2">📙 西敏小要理（107问）</th><th class="mmb-th-d3">📗 海德堡要理（52主日）</th><th class="mmb-th-d4">💡 合一与侧重</th></tr></thead>'
        f'<tbody>{"".join(tr_html)}</tbody>'
        '</table>'
        '</div>'
        '</div>'
    )


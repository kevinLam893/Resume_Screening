"""Generate 10 fictional sample resume PDFs for screening tests."""
from pathlib import Path

import fitz

OUT_DIR = Path(__file__).resolve().parents[1] / "storage" / "sample_resumes"

RESUMES = [
    {
        "filename": "01_前端工程师_陈思远.pdf",
        "text": """陈思远
前端开发工程师 | 6年经验
手机：13810001001  邮箱：chen.siyuan@example.com  城市：广州

求职意向
高级前端工程师 / Web 前端负责人

专业技能
- 精通 Vue 3、React、TypeScript、Vite、Webpack
- 熟悉 Element Plus、Pinia、Vue Router、微前端 qiankun
- 了解 Node.js、NestJS、性能优化、埋点与可视化
- 熟悉 Git、CI/CD、单元测试 Vitest

工作经历
2021.03 - 至今  星河科技  高级前端工程师
- 主导企业中后台重构，Vue3 + TS，首屏加载时间下降 40%
- 搭建组件库与微前端基座，支撑 8 个业务子系统
- 推动前端规范与 Code Review，带教 3 名初级工程师

2018.07 - 2021.02  云帆网络  前端工程师
- 负责电商运营后台与 H5 活动页开发
- 完成大促活动页性能优化与多端适配

教育背景
2014.09 - 2018.06  华南理工大学  软件工程  本科
""",
    },
    {
        "filename": "02_Java后端_王浩然.pdf",
        "text": """王浩然
Java 后端开发工程师 | 8年经验
手机：13810001002  邮箱：wang.haoran@example.com  城市：深圳

求职意向
Java 高级开发 / 后端架构师方向

专业技能
- 精通 Java、Spring Boot、Spring Cloud、MyBatis-Plus
- 熟悉 MySQL、PostgreSQL、Redis、Kafka、RabbitMQ
- 了解分布式事务、高并发、限流熔断、链路追踪
- 熟悉 Docker、Kubernetes、Jenkins

工作经历
2020.05 - 至今  蓝桥金服  高级 Java 工程师
- 负责支付清结算核心链路，日均千万级订单
- 设计分库分表与消息最终一致性方案，故障率下降 60%
- 主导优惠券中心与账户服务拆分

2016.07 - 2020.04  迅达电商  Java 开发工程师
- 商城订单、库存、售后服务开发与维护
- 完成大促压测与热点缓存改造

教育背景
2012.09 - 2016.06  中山大学  计算机科学与技术  本科
""",
    },
    {
        "filename": "03_C++工程师_赵明轩.pdf",
        "text": """赵明轩
C++ 开发工程师 | 7年经验
手机：13810001003  邮箱：zhao.mingxuan@example.com  城市：北京

求职意向
C++ 高级工程师 / 基础架构方向

专业技能
- 精通 C++11/14/17、STL、多线程、网络编程
- 熟悉 Linux、TCP/IP、gRPC、Protobuf、CMake
- 了解性能分析、内存优化、高吞吐服务设计
- 有游戏服务器 / 音视频相关经验

工作经历
2019.08 - 至今  极光互动  高级 C++ 工程师
- 负责实时对战服务器核心模块，支持十万级在线
- 优化网络层与对象池，平均延迟降低 25%
- 参与跨平台客户端公共库开发

2017.03 - 2019.07  数智安防  C++ 软件工程师
- 负责视频接入网关与流媒体转发模块
- 完成崩溃分析与内存泄漏治理

教育背景
2013.09 - 2017.06  北京理工大学  计算机科学与技术  本科
""",
    },
    {
        "filename": "04_AI算法工程师_李雨桐.pdf",
        "text": """李雨桐
AI 算法 / LLM 应用开发工程师 | 5年经验
手机：13810001004  邮箱：li.yutong@example.com  城市：上海

求职意向
大模型应用工程师 / NLP 算法工程师

专业技能
- 熟悉 Python、PyTorch、Transformers、LangChain
- 熟悉 RAG、向量检索、Embedding、Prompt Engineering
- 了解 FastAPI、pgvector、Milvus、模型微调 LoRA
- 有文本分类、信息抽取、对话系统落地经验

工作经历
2022.01 - 至今  智言科技  AI 应用工程师
- 搭建企业知识库 RAG 系统，准确率提升至 86%
- 负责简历解析与智能筛选流水线，支持多格式文档
- 对接 DeepSeek / 开源模型，完成成本与效果权衡

2019.07 - 2021.12  云图数据  机器学习工程师
- 负责用户画像与推荐特征工程
- 完成文本分类与意图识别模型上线

教育背景
2016.09 - 2019.06  复旦大学  计算机技术  硕士
2012.09 - 2016.06  华东师范大学  数学与应用数学  本科
""",
    },
    {
        "filename": "05_测试工程师_周婉清.pdf",
        "text": """周婉清
测试开发工程师 | 6年经验
手机：13810001005  邮箱：zhou.wanqing@example.com  城市：杭州

求职意向
高级测试工程师 / 测试开发

专业技能
- 精通功能测试、接口测试、自动化测试
- 熟悉 Pytest、Selenium、Appium、Postman、JMeter
- 了解 CI/CD、质量度量、缺陷管理、SQL
- 有测试平台与数据构造工具开发经验

工作经历
2021.04 - 至今  启航出行  测试开发工程师
- 搭建接口自动化平台，覆盖核心交易链路 90%
- 推动质量门禁接入流水线，线上缺陷下降 35%
- 负责性能压测与稳定性回归

2018.06 - 2021.03  易购零售  测试工程师
- 负责商城前后端功能与兼容性测试
- 建立用例库与冒烟回归套件

教育背景
2014.09 - 2018.06  杭州电子科技大学  软件工程  本科
""",
    },
    {
        "filename": "06_产品经理_吴佳宁.pdf",
        "text": """吴佳宁
产品经理 | 7年经验
手机：13810001006  邮箱：wu.jianing@example.com  城市：广州

求职意向
高级产品经理 / ToB 产品负责人

专业技能
- 擅长需求分析、原型设计、版本规划、数据驱动迭代
- 熟悉 Axure、Figma、SQL、埋点分析
- 有招聘 SaaS、CRM、中后台产品经验
- 擅长跨部门协作与商业化方案设计

工作经历
2020.09 - 至今  才云科技  高级产品经理
- 负责智能招聘产品线，覆盖简历管理、面试排期、人才库
- 主导 AI 筛选功能上线，HR 筛选效率提升 50%
- 协调研发/设计/销售，完成从 0 到 1 商业化试点

2017.04 - 2020.08  联通软件  产品经理
- 负责企业内部协同办公与审批流产品
- 完成需求评审、PRD、验收与运营复盘

教育背景
2013.09 - 2017.06  暨南大学  信息管理与信息系统  本科
""",
    },
    {
        "filename": "07_项目经理_郑启明.pdf",
        "text": """郑启明
项目经理 / 交付经理 | 9年经验
手机：13810001007  邮箱：zheng.qiming@example.com  城市：成都

求职意向
IT 项目经理 / 交付负责人

专业技能
- 精通项目管理、进度风险管控、干系人沟通
- 熟悉 Scrum、看板、瀑布，持有 PMP
- 了解软件开发生命周期、质量与变更管理
- 有金融、政务、大型集成项目交付经验

工作经历
2018.11 - 至今  成渝数科  项目经理
- 主导智慧园区数字化项目，团队 20+ 人，按期上线
- 建立周报/里程碑/风险台账机制，客户满意度 95%
- 协调外包与自研团队，控制范围蔓延

2015.07 - 2018.10  华信集成  实施顾问 / 项目经理
- 负责 ERP 与 OA 集成交付
- 完成需求调研、方案评审与上线运维交接

教育背景
2011.09 - 2015.06  电子科技大学  信息管理与信息系统  本科
""",
    },
    {
        "filename": "08_Go后端_孙博文.pdf",
        "text": """孙博文
Go 后端开发工程师 | 5年经验
手机：13810001008  邮箱：sun.bowen@example.com  城市：深圳

求职意向
Go 高级开发 / 云原生后端

专业技能
- 精通 Go、Gin、gRPC、微服务治理
- 熟悉 PostgreSQL、Redis、Kafka、Elasticsearch
- 了解 Kubernetes、Prometheus、OpenTelemetry
- 有高并发网关与任务调度系统经验

工作经历
2021.06 - 至今  海川云  Go 开发工程师
- 负责开放平台 API 网关，QPS 峰值 8 万
- 设计异步任务调度与重试框架
- 推动服务可观测性建设，平均排障时间缩短 40%

2019.07 - 2021.05  码力互联  后端工程师
- 使用 Go 重构原 PHP 服务，稳定性提升明显
- 负责消息推送与设备管理模块

教育背景
2015.09 - 2019.06  深圳大学  计算机科学与技术  本科
""",
    },
    {
        "filename": "09_全栈工程师_何嘉慧.pdf",
        "text": """何嘉慧
全栈开发工程师 | 4年经验
手机：13810001009  邮箱：he.jiahui@example.com  城市：厦门

求职意向
全栈工程师 / Node.js + Vue

专业技能
- 前端：Vue3、TypeScript、Element Plus、Tailwind
- 后端：Node.js、NestJS、Express、Prisma
- 数据库：MySQL、PostgreSQL、Redis
- 其他：Docker、Nginx、REST API 设计

工作经历
2022.03 - 至今  青柠互动  全栈工程师
- 独立负责内容运营后台从 0 到 1，前后端一体交付
- 实现权限体系、审批流与数据看板
- 完成小程序配套 API 与管理端联调

2020.07 - 2022.02  海西软件  软件工程师
- 参与政务申报系统前后端开发
- 负责表单引擎与附件上传模块

教育背景
2016.09 - 2020.06  厦门大学  软件工程  本科
""",
    },
    {
        "filename": "10_运维DevOps_刘振宇.pdf",
        "text": """刘振宇
运维 / DevOps 工程师 | 6年经验
手机：13810001010  邮箱：liu.zhenyu@example.com  城市：武汉

求职意向
DevOps / SRE / 运维开发

专业技能
- 精通 Linux、Shell、Python 运维脚本
- 熟悉 Docker、Kubernetes、Helm、GitLab CI、Jenkins
- 了解 Prometheus、Grafana、ELK、Nginx、Terraform
- 有高可用架构、应急响应、成本优化经验

工作经历
2020.02 - 至今  云启科技  DevOps 工程师
- 搭建多环境 CI/CD，发布时长从 40 分钟降到 8 分钟
- 负责 K8s 集群治理与监控告警体系建设
- 推动基础设施即代码，降低人为变更风险

2018.06 - 2020.01  中部互联  运维工程师
- 负责机房服务器与业务系统巡检
- 完成日志中心与备份恢复演练

教育背景
2014.09 - 2018.06  武汉理工大学  网络工程  本科
""",
    },
]


def make_pdf(path: Path, text: str) -> None:
    doc = fitz.open()
    page = doc.new_page(width=595, height=842)  # A4
    rect = fitz.Rect(48, 48, 547, 794)
    page.insert_textbox(
        rect,
        text.strip() + "\n",
        fontsize=11,
        fontname="china-s",
        align=fitz.TEXT_ALIGN_LEFT,
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(path)
    doc.close()


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for item in RESUMES:
        out = OUT_DIR / item["filename"]
        make_pdf(out, item["text"])
        print("wrote", out.name)
    print("done", len(RESUMES), "files ->", OUT_DIR)


if __name__ == "__main__":
    main()

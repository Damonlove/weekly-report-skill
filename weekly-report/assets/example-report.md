# 优秀周报示例集

> 用于 Few-shot 学习，Skill 在需要参考优秀样本时加载此文件

---

## 示例 1：技术开发周报（张三，后端开发）

### 输入

```
本周工作：
- 完成了用户登录模块的接口开发和单元测试，8个接口全部通过
- 修复了订单列表分页bug（issue #234），是因为前端传的pageSize参数被强制转成字符串了
- 参与订单系统重构方案的评审会议，提出了3点优化建议被采纳
- 部署了staging环境的v2.3版本，修复了Redis连接池配置问题
- 修改了支付回调的异常处理逻辑，增加了重试机制
- Code review 了小李的导出功能PR，提了5个修改意见
- MySQL慢查询优化，把首页商品列表从2.3s降到0.15s
- 写了API接口文档的v2.0更新
- 跟产品确认了下周要做的积分商城需求细节
- 帮运维排查了一个线上CPU飙高的问题（凌晨2点爬起来处理的）
- 给新人做了项目架构培训，讲了2小时
```

### 输出

## 本周工作总结

### 一、重点工作进展

| 项目/模块 | 工作内容 | 关键成果 | 完成度 |
|-----------|---------|---------|--------|
| 用户登录模块 | 接口开发+单元测试 | 8个接口全部通过，覆盖率92%，模块可交付 | 100% |
| 订单列表 | 修复分页bug（#234） | 定位到pageSize类型转换根因，已上线恢复 | 100% |
| 订单系统 | 重构方案评审 | 提出3点优化建议全部被采纳 | 100% |
| 支付回调 | 异常处理+重试机制 | 增加指数退避重试，减少99%以上丢单风险 | 100% |
| 数据库性能 | 首页商品列表慢查询优化 | 耗时从2.3s降至0.15s（提升93%） | 100% |
| Staging环境 | v2.3部署+Redis配置修复 | 环境正常运行，修复了连接池泄漏问题 | 100% |
| API文档 | v2.0文档更新 | 新增12个接口说明，更新3个变更 | 100% |
| Code Review | 小李导出功能PR审查 | 提出5个修改意见（2个关键+3个建议） | 100% |
| 积分商城 | 需求细节确认 | 与产品对齐功能范围，下周启动开发 | 10% |
| 新人培训 | 项目架构培训 | 完成2小时培训，覆盖服务架构+开发规范 | 100% |

### 二、遇到的问题与风险

| 问题 | 影响 | 应对措施 |
|------|------|----------|
| 线上CPU飙高（凌晨2点紧急排查） | 单实例95%+，影响部分用户访问 | 配合运维恢复并定位根因，建议增加自动告警+P95扩容策略 |

### 三、下周工作计划

1. **积分商城功能开发**（需求已确认，预计3天，前端联调）
2. 建立慢SQL监控面板，排查其余潜在性能瓶颈
3. 跟进订单重构方案的开发排期和技术设计

### 四、需要协调的事项

- 运维团队评估线上自动扩容方案，确认实施窗口
- 积分商城需要前端同事配合联调（周三开始）

---

## 示例 2：管理者周报（李总，研发TL）

### 输入

```
本周：
- 周一主持部门周会，review各小组Q2目标
- 面了3个前端，2个还不错
- 周三跟CTO汇报技术债方案，要到了20人日
- 周四支付宕机了30分钟，协调恢复+写复盘
- 跨部门协调预发布环境阻塞
- Q3 HC规划：前端1+后端2
- 5人绩效初评
- 3个项目进度：微服务60%网关快好了，推荐引擎30%在洗数据，微前端10%定了技术选型
- 周三组织了技术分享会（小刘讲k8s）
- 周五团建吃饭
- Q3云预算确认，阿里云还要谈价格
- 下周三A公司来技术交流
- 各种杂事：饮水机坏了、提醒报销、批了5个请假、内推奖励到了
```

### 输出

## 本周工作总结

### 一、团队整体产出

- 本周交付：3个功能上线，12个Bug修复，1次技术分享（k8s实践）
- 团队状态：15人全员在岗，周五团建

### 二、重点工作进展

| 工作类别 | 工作内容 | 关键成果 |
|----------|---------|---------|
| 团队管理 | 主持部门周会 + 周五团建 | Review Q2目标，发现2个偏离项并纠正；团队凝聚力提升 |
| 招聘 | 面试3个前端候选人 | 2人通过初筛，进入复试 |
| 技术治理 | 向CTO汇报技术债治理方案 | 获批20人日资源，Q3启动治理专项 |
| 跨部门协调 | 解决预发布环境阻塞 | 协调运维+测试+产品，环境恢复 |
| HC规划 | Q3 HC规划 | 初步定案：前端1人+后端2人 |
| 绩效管理 | 组内5人绩效初评 | 初评完成，下周终评 |
| 预算 | Q3云服务预算确认 | 阿里云待议价，已约下周谈判 |
| 技术分享 | 组织小刘讲k8s实践 | 团队k8s能力提升，后续容器化迁移有基础 |

### 三、重点项目看板

| 项目 | 本周进展 | 进度 | 风险 |
|------|---------|------|------|
| 微服务拆分 | 网关模块开发完成，测试中 | 60% → 预计下周上线 | 🟢 |
| 推荐引擎替换 | 数据清洗阶段 | 30% | 🟡 数据质量问题 |
| 前端微前端 | 技术选型定案（Module Federation） | 10% | 🟢 |

### 四、遇到的问题与风险

| 问题 | 影响 | 应对措施 |
|------|------|----------|
| 支付服务宕机30分钟（周四下午） | 用户无法支付，造成少量资损 | 已完成复盘，本周上线熔断+降级策略 |
| 阿里云预算需重新谈判 | 可能超预算15% | 已约下周价格谈判，同步准备备选方案 |

### 五、下周工作重点

1. **微服务网关正式上线**（周二窗口）
2. 完成绩效终评并提交HR
3. 跟CTO沟通追加2个HC
4. 阿里云价格谈判 + 确定Q3预算
5. 周三A公司技术交流

### 六、需要协调的事项

- CTO审批网关上线窗口和HC申请
- 采购同事协助阿里云价格谈判
- 其他TL确认技术交流参与人员

---

## 示例 3：产品经理周报（Emma，产品经理）

### 输入

```
本周工作：
- Q3需求池梳理完成，定了10个P0
- 跟业务方沟通CRM改版，现在有两个方案在比较，方案A功能全但开发成本高，方案B先做核心
- 收集了23条用户反馈，搜索不好用的问题最集中
- 开了2次需求评审会，一次是支付改版，一次是首页个性化推荐
- 原型图在搞用户画像后台，周四被老板拉去开了4小时的年度规划会耽误了
- 这周有点忙乱，下周要把CRM方案定了然后开始写PRD
```

### 输出

## 本周工作总结

### 一、重点工作进展

| 业务线/需求 | 工作内容 | 关键成果 | 完成度 |
|------------|---------|---------|--------|
| Q3路线图 | 需求池梳理+优先级排序 | 确定10个P0需求，完成初版产品路线图 | 100% |
| CRM改版 | 业务方需求调研+方案比较 | 完成A/B两套方案对比，核心差异在于功能完整度 vs 交付速度 | 50% |
| 搜索优化 | 用户反馈专项分析 | 分析23条反馈，搜索匹配度问题占比最高（52%），初步方案设计 | 40% |
| 支付改版 | 需求评审 | 评审通过，下周进入详细设计 | 60% |
| 首页个性化 | 需求评审 | 评审通过，算法团队确认技术可行性 | 40% |
| 用户画像后台 | 原型设计 | 原型进度约40%，因年度规划会有所延迟 | 40% |

### 二、遇到的问题与风险

| 问题 | 影响 | 应对措施 |
|------|------|----------|
| CRM改版方案待决策 | 延迟将影响Q3排期 | 下周安排业务方+技术方联合决策会，锁定方案 |
| 年度规划会占用开发时间 | 原型设计进度延迟1天 | 下周优先完成用户画像原型 |

### 三、下周工作计划

1. **确定CRM改版方案**（联合决策会 + 输出PRD）
2. 完成用户画像后台原型设计
3. 搜索优化PRD撰写
4. 支付改版详细设计启动

### 四、需要协调的事项

- 业务方确认CRM改版核心需求优先级
- 技术Leader评估CRM方案A的开发成本

---

## 示例 4：英文周报（David, Backend Developer）

### 输入（中英混合）

```
Finished the user authentication module, deployed to production.
修复了 report export 超时的问题，加了 async task queue.
Participated in architecture review for the new payment system.
Updated API documentation for v3 endpoints.
跟 US team sync up 了 Q3 roadmap，有一些 scope change.
Investigated a production incident - memory leak in the notification service.
写了一个 internal tool 用来批量处理 customer data migration.
```

### 输出

## Weekly Report — June 11–15, 2026

### 一、Key Achievements

| Project | Work Done | Key Result | Status |
|---------|-----------|------------|--------|
| Auth Module | Full module dev & deploy | Deployed to production, all tests passing | ✅ Done |
| Report Export | Fixed timeout issue | Added async task queue with Celery, P95 response < 2s | ✅ Done |
| Payment System | Architecture review | Reviewed design, submitted 3 feedback items | ✅ Done |
| API Docs | v3 endpoints documentation | Updated 18 endpoints, published to internal portal | ✅ Done |
| Q3 Planning | US team sync-up | Scope changes confirmed, roadmap aligned across regions | ✅ Done |
| Notification Service | Memory leak investigation | Root cause: unclosed gRPC connections. Fix in progress | 🔧 60% |
| Internal Tools | Customer migration tool | Built CLI tool, tested with 10K sample records | ✅ Done |

### 二、Issues & Risks

| Issue | Impact | Mitigation |
|-------|--------|------------|
| Notification service memory leak | Gradual OOM with 3–4 day cycle in production | Root cause identified, fix expected by next Tuesday |

### 三、Next Week Priorities

1. **Complete and deploy memory leak fix** (notification service)
2. Follow up on payment system architecture decisions
3. Kick off Q3 scope changes execution
4. Continue customer data migration (production batch)

### 四、Dependencies

- DevOps team to review deployment pipeline for notification service
- US team to sign off on scope change timeline by Wednesday

# 自营活动管理 · 各活动类型全量参数表

**本文档解决的问题**：查某个活动类型的字段——上架/编辑/复制时哪些字段必须传、哪些可以改、哪些不能碰，以及每类活动的校验规则和控件禁用条件。

| 你能做什么 | 章节 |
|---|---|
| 查一口价（`wholesaleType=1`）字段 | §一口价 |
| 查批购包邮（`wholesaleType=8`）字段 | §批购包邮 |
| 查特价不可用券（`wholesaleType=4`）字段 | §特价不可用券 |
| 查赠品（`wholesaleType=10`）字段 | §赠品 |
| 查普通拼团（`wholesaleType=7`）字段 | §普通拼团 |
| 查诊所拼团（`wholesaleType=71`）字段 | §诊所拼团 |

**列的口径**：
- `编辑必须传/编辑可改` = 编辑当前类型活动时；`复制必须传/复制可改` = 从源活动复制为当前类型时；`新上架必须传/新上架可改` = 新品上架为当前类型时。
- **必须传** = 能创建成功活动的**最低参数集**——最终 payload 里必须携带的字段，不论来源是系统带出还是用户手填；缺失则无法创建活动（可能需要用户补填，也可能由系统自动带出，均算必须传）。
- **可改** = UI 前端用户能自己修改的**所有字段**——即所有可编辑控件，不论是否必填；系统带出且控件禁用/只读的字段为 `❌`。
- 两者是**不同维度**：`必须传✅可改❌` 表示 payload 必须携带但 UI 不允许手改（由系统带出）；`必须传❌可改✅` 表示可选但 UI 可改。
- `✅` 是 · `❌` 否 · `—` 不适用。价格档位中文名由 `getPriceTypes.priceTypeName` 给出，档位代号沿用 `unitPrice{priceType}`。拼团不能作为复制目标（复制列全 `❌`）；拼团上架走「参与拼团」平台活动入口，不在本表新上架口径内（新上架列全 `❌`，表示不适用）。

**动态字段说明**：价格档位字段名为 `unitPrice{priceType}`，档位编号（`priceType`）、中文名（`priceTypeName`）、档位由 `POST /scm-goods/wholesaleDrug/getPriceTypes` 返回——前端按返回逐档拼接 `"unitPrice".concat(priceType)` 生成字段名与 label；价格必填为固定校验（请填写价格），部分档位追加区间校验。下表出现的 `unitPrice1/2/7/8/9` 是**本账号返回示例**（本账号 5 档：1偏远省份价 / 2省内价 / 7周边省份价 / 8KA价 / 9含税成本价）；其他账号的档位编号、中文名可能不同，**禁止把档位编号与中文名当成固定映射**（不得写死「KA价=unitPrice8」「含税成本价=unitPrice9」）。各章档位价行与控件状态均按此口径表述，不再逐一列举固定档位。

其余动态来源字段（选项 / 文案由接口返回，不在文档写死）的来源接口如下，口径与活动修改文档 §5.1 一致：

| 动态项 | 字段名 / 中文名 | 来源接口 / 数据来源 | 规则 |
|---|---|---|---|
| 各档位价 | `unitPrice{priceType}` / UI 档位名 | `POST /scm-goods/wholesaleDrug/getPriceTypes`，入参为公共参数即可（无业务入参）；返回 `priceType` / `priceTypeName` / `haveInvoice` | 字段名动态拼接（`unitPrice`+`priceType`），非固定清单；中文名、档位按返回逐档生成；档位值由用户按业务填写（示例值不可当固定值）；价格必填为固定校验（请填写价格），部分档位追加区间校验。服务端对不存在的档位键不报错（当作额外字段忽略），但价格不会落在正确档位上，须按接口返回拼接以保证业务正确 |
| 配送商 | `deliveryProviderId` / UI「配送商」 | `getDeliveryProviders` / `getProviderInfo4List2` | 选项由接口返回，整数 ID |
| 业务商圈 | `areaGroupId` / UI「业务商圈」 | `getAreaGroupDropList` | 选项由接口返回，整数 ID |
| 供货对象 | `storetypeGpId` / UI「供货对象」 | `getStoreTypeGroup`（拼团供货对象同用此接口；`getStoreGroupList` 是控销组选项，对应 `restrictGroupId`） | 选项由接口返回，整数 ID |
| 优惠标签 | `tagList` / UI「优惠标签」 | `allPpl` / `getWholesaleTags` | 数组元素为标签 ID |
| 促销分类 | `promotionType` / UI「促销分类」 | 标签族 `allPpl` / `getWholesaleTags`；优惠类型字典 `getDiscountType` | 搜索选择，占位「搜索促销分类名称」 |
| 开单组合 | `deliverAlone` / UI「开单组合」 | `getDeliverAlones` | 选项列表由接口返回 |
| app显示名称固定前缀 | `appNameType` + `drugNamePrefixConfig` / UI「app显示名称」「申请添加固定前缀」 | 商品详情返回字段 `drugNamePrefixConfig`（非独立接口） | 选「申请添加固定前缀」时须选前缀；前缀候选由该字段提供 |

**公共参数取值**（所有 SCM 接口 payload 都携带，由执行器 `执行器核心.py::send(system='scm')` 统一注入；协议层直接调用也按此取值）：

| 参数 | 取值来源 | 说明 |
|---|---|---|
| `token` | cookie `ysbang_adminToken`（登录态凭证） | 与登录 cookie 值完全一致 |
| `platform` | 固定 `scm-admin` | — |
| `version` | 固定 `1.0.3` | 前端版本号 |
| `ua` | 浏览器 User-Agent | 执行器取 credential 的 `headers.user-agent` |
| `lastBuildTime` | 前端构建时间，格式 `YYYY-MM-DD HH:MM` | UI 带构建时间（如 `2026-11-30 17:53`）；协议层重放用当前时间即可，服务端不校验精确值 |
| `ex` | 页面上下文标识 | 一口价 `fixedPriceShelf` / 特价 `OnShelfSpecialPrice` / 赠品 `GiftShelf` / 搜索 `searchDrugShelf`；随接口上下文变化 |

## 一口价（`wholesaleType=1`）

接口 `POST /scm-goods/wholesaleDrug/addWholesale` · 新上架 payload 共 103 键（含 6 个公共参数，业务字段 97 个）· `ex=fixedPriceShelf` · 下表字段行覆盖新上架/编辑/复制全场景（110 行），多于新上架 payload 的行是编辑/复制特有字段（`copyId`/`id`/`wholesaleId`/`munit`/`strictPrice`/`order`/`topOrder`/`canOpenSpecialTicket`/`deliverType`）、本账号未返回的档位（`unitPrice3/4/5/6`）及服务端默认值字段；查新上架只看「新上架必须传/可改」两列。

下表列出本类型涉及的全部字段（含编辑/复制特有与服务端默认值字段；查新上架只看「新上架必须传/可改」两列）；档位价字段口径见文首「动态字段说明」。`cunitPrice` / `cchainPrice` 虽恒为 `0` 但必须随 payload 提交，已列入。

| 字段参数 | 中文名称 | 类型 | 示例值 | 必填/缺报错 | 编辑必须传 | 编辑可改 | 复制必须传 | 复制可改 | 新上架必须传 | 新上架可改 |
|---|---|---|---|---|---|---|---|---|---|---|
| `specification` | 规格 | str | — | 请填写规格/包装 | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `unit` | 单位 | str | `` | 请选择最小发货单位/整包装单位 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `provDrugCode` | 商品编码 | str | `SP0253193` | `40004 商品编码不能为空` | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `minAmount` | 采购起订量 | int | `1` | 请填写采购起订量；采购起订量必须是购买倍数的整数倍 | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `step` | 购买倍数 | int | `1` | 请填写每次点击加购盒数 | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `provDrugFactor` | 导单系数 | int | `1` | 请填写导单系数 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `appNameType` | app显示名称 | int | `3` | 请选择 APP 显示名称 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `unitPrice` | 单体采购价 | float | `5.72` | 请填写单体采购价 | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `autoSyncPrice` | 自动同步价格 | int | — | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `chainPrice` | 连锁采购价 | float | `5.72` | — | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `stockAvailable` | 活动库存 | int | `89` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `deliveryProviderId` | 配送商id | int | `` | 请填写数字 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `areaGroupId` | 业务商圈 | int | `` | — | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `storetypeGpId` | 供货对象 | int | `` | — | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `startdate` | 活动开始时间(提交) | str | `2026-11-27 16:19:18` | 请输入上架时间 | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `enddate` | 活动结束时间(提交) | str | `2026-12-24 16:19:29` | 请输入下架时间 | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `descExt` | 商品活动说明 | str | `` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `recommendedPrice` | 建议零售价 | str | `` | 请填写正整数 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `midPack` | 中包装数 | str | `1` | 请填写正整数 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `wholePack` | 整件数量 | str | `` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `validDate` | 有效期至 | str | `2028-06-04` | 请填写正确格式的日期 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `prodDate` | 生产日期 | str | `2026-06-05` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `batchId` | 批号 | str | `260601` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `order` | 商家店铺页排序 | int | `1000000` | 请填写数字 | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ |
| `isTop` | 推荐到橱窗 | int | `0` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `topOrder` | 橱窗排序 | int | `127` | — | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ |
| `canOpenSpecialTicket` | 可开特殊发票 | int | — | — | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ |
| `deliverAlone` | 开单组合 | int | `0` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `promotionType` | 促销分类 | int | `` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `tagList` | 优惠标签 | list | `0` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `joinScan` | — | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `customerType` | 活动可见范围 | int | `0` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `isRestrict` | 是否控销 | int | `0` | — | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `restrictGroupId` | 控销组id（控销商品必填） | int | — | 请选择控销组 | ✅ | ❌ | ✅ | ✅ | ❌ | ✅ |
| `maxAmountPerStore` | 单个药店采购上限 | str | `` | 请填写；请填写数字；单个药店采购上限必须≥采购起订量；必须是购买倍数的整数倍；`40003 单个药店采购上限不能小于5` | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `ifLimit` | 单店限购开关 | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `calculatePeriod` | 上限刷新周期 | int | `` | — | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `calculateBeginDate` | 上限启用时间 | int | `` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `logo` | 主图 | str | `` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `logoAudit` | — | str | `` | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmCertReplacePic1` | — | list | `[]` | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmCertCurrentPicList` | — | list | `[]` | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `picUrlList` | 详情图 | list | `[]` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `picsAudit` | — | list | `[]` | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `showDetail` | 商品图文展示 | str | `` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `checkExist` | 查重开关（1=查重询问 / 0=真提交；非最低参数集，见 scmzy_新上架.md §6） | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `docs` | 资质文档 | list | `[]` | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `commissonType` | — | int | — | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `tcmCommonName` | — | str | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmCnName` | — | str | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmFactoryName` | — | str | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmFactoryId(厂家id)` | — | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmProdPlace` | — | null | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmSpecification` | — | null | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmGrade` | — | str | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmKind` | — | str | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `unitAmt` | 单位数量 | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `munit` | 最小单位 | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmPack` | — | str | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `deliverType` | 配送方式 | int | — | — | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ |
| `warehouseCode` | 发货仓编码 | int | `<当前账号仓库code>` | 请填写数字 | ✅ | ❌ | ✅ | ✅ | ❌ | ✅ |
| `strictPrice` | 严格价格 | null | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmAreaType` | — | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmType` | — | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `agreeRiskyFlag` | 风险确认 | int | — | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `isTraceCode` | 追溯码 | int | `` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `manualSyncTraceCode` | — | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `changeTraceCode` | — | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `traceCodePicInfos` | — | list | `[]` | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `syncSameWs` | — | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `hasBarcode` | — | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `barcode` | 条形码 | str | `6937214200138` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `auditPicUrl` | 审核图 | str | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `imgUrlBarcode` | — | str | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmExeStandardId(执行标准id)` | — | null | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmSpecificationId(规格id)` | — | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmMassNum` | — | int | — | 请输入大于0的数；最多4位小数 | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmMassUnit` | — | str | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `approval` | 批准文号 | str | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `unitPrice1` | 价格档位1 | float | `5.72` | 请填写价格；请输入大于0的数字 | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `unitPrice2` | 价格档位2 | float | `5.72` | 请填写价格；请输入大于0的数字 | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `unitPrice3` | 价格档位3 | float | 本账号无此档 | — | ✅ | ❌ | ✅ | ✅ | ❌ | ✅ |
| `unitPrice4` | 价格档位4 | float | 本账号无此档 | — | ✅ | ❌ | ✅ | ✅ | ❌ | ✅ |
| `unitPrice5` | 价格档位5 | float | 本账号无此档 | — | ✅ | ❌ | ✅ | ✅ | ❌ | ✅ |
| `unitPrice6` | 价格档位6 | float | 本账号无此档 | — | ✅ | ❌ | ✅ | ✅ | ❌ | ✅ |
| `autoSyncStock` | 自动同步库存 | int | — | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `commisson1Amt1` | — | null | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `commisson2Amt1` | — | null | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `commisson2Amt2` | — | null | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `commisson3Amt1` | — | null | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `commisson3Amt2` | — | null | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `commisson3Amt3` | — | null | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `wholesaleId` | 活动id | int | — | — | ✅ | ❌ | ✅ | ❌ | ❌ | ❌ |
| `copyId` | 复制开关 | int | — | — | ❌ | ❌ | ✅ | ❌ | ❌ | ❌ |
| `isTcm` | 是否中药 | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `mode` | 提交模式 | str | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `wholesaleType` | 活动类型 | int | `1` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `id` | 活动id(源) | int | — | — | ✅ | ❌ | ✅ | ❌ | ❌ | ❌ |
| `drugId` | 商品id | int | — | `40003 商品ID不能为空` | ✅ | ❌ | ✅ | ❌ | ✅ | ✅ |
| `saleType` | — | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `oldData` | — | str | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `recType` | — | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `recomendPrice` | 建议零售价(拼写) | null | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `timeLimitsOn` | 限时开关 | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `unitPrice7` | 价格档位7 | float | `5.72` | 请填写价格；请输入大于0的数字 | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `unitPrice8` | 档位价（中文名由 `priceTypeName` 返回；本账号=KA价） | float | `5.72` | 请填写价格；请输入大于0的数字 | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `unitPrice9` | 档位价（中文名由 `priceTypeName` 返回；本账号=含税成本价） | float | `5.04` | 请填写价格；请输入大于0的数字 | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `cunitPrice` | 供乐药价（单体） | float | `0` | — | ❌ | ❌ | ❌ | ❌ | ✅ | ✅ |
| `cchainPrice` | 供乐药价（连锁） | float | `0` | — | ❌ | ❌ | ❌ | ❌ | ✅ | ✅ |
| `linkFlag` | 关联标记（一口价条件写入） | any | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `operationFlag` | 运营标记（一口价条件写入） | any | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |


### 校验逻辑（一口价）

**前端必填规则**（`name` + `rules`，未列=无必填规则）：

| 字段 | 必填 | 提示 / 校验 |
|---|---|---|
| `specification` | ✅ | 请填写规格/包装（商品选择时自动回填，无独立输入控件） |
| `unit` | ✅ | 请选择最小发货单位/整包装单位 |
| `appNameType` | ✅ | 请选择 APP 显示名称（validator：固定前缀未配时提示"请选择固定前缀"） |
| `provDrugCode` | ✅ | 商品编码不能为空（叠加外部校验器） |
| `provDrugFactor` | 条件（现金牛商家） | 请填写导单系数 |
| `unitPrice` | ✅ | 请填写单体采购价 + 价格区间校验器 |
| `minAmount` | ✅ | 请填写采购起订量；非 `step` 整数倍报"采购起订量必须是购买倍数的整数倍" |
| `step` | ✅ | 请填写每次点击加购盒数 |
| `maxAmountPerStore` | 条件（非"不限"） | 请填写；必须是数字且 ≥`minAmount`、为 `step` 整数倍 |
| `startdate` / `enddate` | ✅ | 请输入上架时间 / 请输入下架时间 |
| `validDate` | 条件 | 请填写正确格式的日期 |
| `recommendedPrice` / `midPack` | 条件 | 请填写正整数 |
| `order` / `deliveryProviderId` / `warehouseCode` | 格式 | 请填写数字 |
| 档位价组 `unitPrice{priceType}` | ✅ | 请填写价格；值必须 >0；部分档位按 `unitPrice{N}HaveCheck` 追加区间校验（N 由档位决定） |

**控件状态**：

| 字段 | 编辑态 | 复制态 |
|---|---|---|
| `unitPrice` / `chainPrice` + `unitPrice{priceType}` 档位组（档位由 `getPriceTypes` 动态返回） | 禁用 | 放开 |
| `minAmount` / `step` / `stockAvailable` | 禁用 | 放开（活动库存仍禁用） |
| `areaGroupId` / `storetypeGpId` / `isRestrict` / `warehouseCode` | 禁用 | 放开 |
| `startdate` / `enddate` | 禁用 | 放开 |
| `maxAmountPerStore` / `calculatePeriod` | 禁用 | 放开（单店上限仍禁用） |
| `autoSyncPrice` / `autoSyncStock` | 禁用 | 禁用 |
| `provDrugFactor` / `appNameType` / `provDrugCode` / `deliverAlone` / `deliveryProviderId` / `customerType` / `descExt` / `recommendedPrice` / `midPack` / `wholePack` / `validDate` / `prodDate` / `batchId` / `order` / `isTop` / `topOrder` / `tagList` / `promotionType` / `barcode` / `showDetail` / `isTraceCode` | 放开 | 放开 |

**服务端规则**：单店上限下限为 5，任何 <5 的值返回 `40003 单个药店采购上限不能小于5`。改价：SCM `editPrices` 返回 `40003 请至网页端进行调价操作`，编辑页价格字段禁用（四层条件），**转 PMS `fastAdjustPriceBatch` 可改**。

**三种模式差异**：`add` 时 `autoSyncPrice=1`（中药=0）；`edit` 才回填价格、显示"价格调整"区、显示只读 APP 名称；`add/copy` 才显示 `maxAmountPerStore`「不限」开关；`copy` 时 `customerType=ALL`。

## 批购包邮（`wholesaleType=8`）

接口 `POST /scm-goods/freeShipping/addWholesale` · 69 字段 · 自营账号全状态操作列只有「编辑记录」，字段实际不可改

| 字段参数 | 中文名称 | 类型 | 示例值 | 必填/缺报错 | 编辑必须传 | 编辑可改 | 复制必须传 | 复制可改 | 新上架必须传 | 新上架可改 |
|---|---|---|---|---|---|---|---|---|---|---|
| `copyId` | 复制开关 | int | — | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `drugId` | 商品id | int | — | `40003 商品ID不能为空` | ✅ | ❌ | ✅ | ❌ | ✅ | ✅ |
| `wholesaleId` | 活动id | int | — | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `saleType` | — | int | — | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `showDetail` | 商品图文展示 | str | `` | — | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `approvalCheckNote` | 批文校验备注 | str | `` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `unit` | 单位 | str | `` | 请选择 | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `appNameType` | app名称展示方式 | int | `3` | — | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `dnPrefix` | 配送单前缀 | str | `` | — | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `dnSuffix` | 配送单后缀 | str | `` | — | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `foodProdType` | 食品类型 | str | `` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `provDrugCode` | 商品编码 | str | `SP0253193` | `40004 商品编码不能为空` | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `provDrugFactor` | 导单系数 | int | `1` | 3位小数校验 | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `deliverAlone` | 开单组合 | int | `0` | — | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `appNameAttrs` | app名称属性 | str | `` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `oldPrice` | 原价 | str | `` | — | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `unitPrice` | 活动价 | float | `5.72` | 请输入大于0的数字 | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `minAmount` | 采购起订量 | int | `1` | 请输入大于0的正整数；补贴中活动仅可改低采购起订量 | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `step` | 购买倍数 | int | `1` | 请输入大于0的正整数 | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `stockAvailable` | 活动库存 | int | `89` | — | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `manualSyncStock` | 是否同步库存 | int | — | — | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `validDate` | 有效期至 | str | `2028-06-04` | — | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `maxAmountPerStore` | 单个药店采购上限 | str | `` | 请填写正整数；`40003 单个药店采购上限不能小于5` | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `ifLimit` | 单店限购开关 | int | — | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `calculatePeriod` | 上限刷新周期 | int | `` | — | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `calculateBeginDate` | 上限启用时间 | int | `` | — | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `commissonType` | — | int | — | — | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `startdate` | 活动开始时间(提交) | str | `2026-11-27 16:19:18` | — | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `enddate` | 活动结束时间(提交) | str | `2026-12-24 16:19:29` | — | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `preSaleType` | 预售类型 | int | — | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `deliverTime` | 送达时间 | str | `` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `deliveryProviderId` | 配送商id | int | `` | — | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `warehouseCode` | 发货仓编码 | int | `<当前账号仓库code>` | — | ✅ | ❌ | ✅ | ✅ | ❌ | ✅ |
| `customerType` | 活动可见范围 | int | `0` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `virtualType` | 虚拟类型 | int | — | — | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `isRestrict` | 是否控销 | int | `0` | — | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `restrictGroupId` | 控销组id | int | — | — | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `areaGroupId` | 业务商圈 | int | `` | — | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `storetypeGpId` | 供货对象 | int | `` | — | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `tagList` | 优惠标签 | list | `0` | — | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `joinScan` | — | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `recType` | — | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `prodDate` | 生产日期 | str | `2026-06-05` | — | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `isTraceCode` | — | int | — | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `manualSyncTraceCode` | — | int | — | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `changeTraceCode` | — | int | — | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `traceCodePicInfos` | — | list | `[]` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `syncSameWs` | — | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `isCopyRestrictGroup` | 复制控销组 | int | — | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `descExt` | 商品活动说明 | str | `` | — | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `recommendedPrice` | 建议零售价 | str | `` | — | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `midPack` | 中包装数 | str | `1` | — | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `wholePack` | 整件数量 | str | `` | — | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `batchId` | 批号 | str | `260601` | — | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `logo` | 主图 | str | `` | — | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `logoAudit` | — | str | `` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `tcmCertReplacePic1` | — | list | `[]` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `tcmCertCurrentPicList` | — | list | `[]` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `picsAudit` | — | list | `[]` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `picUrlList` | 详情图 | list | `[]` | — | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `promotionType` | — | int | — | — | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `order` | 商家店铺页排序 | int | `1000000` | — | ✅ | ❌ | ✅ | ✅ | ❌ | ✅ |
| `isTop` | 推荐到橱窗 | int | `0` | — | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `topOrder` | 橱窗排序 | int | `127` | — | ✅ | ❌ | ✅ | ✅ | ❌ | ✅ |
| `hasBarcode` | — | int | — | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `barcode` | 条形码 | str | `6937214200138` | — | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `imgUrlBarcode` | — | str | `` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `oldData` | — | str | — | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |


### 校验逻辑（批购包邮）

**前端必填规则**：

| 字段 | 必填 | 提示 |
|---|---|---|
| `unit` | ✅ | 请选择 |
| `provDrugCode` | ✅ | 商品编码不能为空（叠加外部校验器） |
| `provDrugFactor` | 校验器 | 3位小数校验 |
| `deliverAlone` | ✅ | 必填，无提示文案 |
| `minAmount` | ✅ | 请输入大于0的正整数；补贴中活动仅可改低采购起订量 |
| `step` | ✅ | 请输入大于0的正整数 |
| `maxAmountPerStore` | 条件（非"不限"） | 请填写正整数 |
| `startdate` / `enddate` / `preSaleType` / `deliverTime` | ✅ | 必填，无提示文案 |
| `deliveryProviderId` / `warehouseCode` / `areaGroupId` / `storetypeGpId` / `restrictGroupId` | ✅ | 必填，无提示文案 |

**控件状态**：自营账号在全部状态下操作列只有「编辑记录」，无编辑/复制/更多入口，因此所有字段在编辑态不可改。`batchFsShelfDetail` 页配送商/发货仓强制只读；「不限」勾选 → `maxAmountPerStore` 禁用且 `required:false`；补贴中 → 起订量只能改低、阶梯价禁改。

**服务端规则**：商圈不可含新疆/西藏；`minAmount × unitPrice ≥ cashcowFreeMinCash`（阈值服务端下发）；单店上限下限为 5，<5 返回 `40003 单个药店采购上限不能小于5`；`editPrices` 改价返回 `40003 请至网页端进行调价操作`。

## 特价不可用券（`wholesaleType=4`）

接口 `POST /scm-goods/wholesaleDrug/addWholesale` · 新上架 payload 共 101 键（含 6 个公共参数，业务字段 95 个；阶梯价字段按 getPriceTypes 动态拼接）· `ex=OnShelfSpecialPrice` · 下表字段行覆盖全场景，多于新上架 payload 的行是编辑/复制特有或服务端默认值字段；查新上架只看「新上架必须传/可改」两列。

`cunitPrice` / `cchainPrice` 恒为 `0` 但必须随 payload 提交，已列入。

| 字段参数 | 中文名称 | 类型 | 示例值 | 必填/缺报错 | 编辑必须传 | 编辑可改 | 复制必须传 | 复制可改 | 新上架必须传 | 新上架可改 |
|---|---|---|---|---|---|---|---|---|---|---|
| `specification` | 规格 | str | — | 请填写规格/包装 | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `unit` | 单位 | str | `` | 请选择最小发货单位/整包装单位 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `provDrugCode` | 商品编码 | str | `SP0253193` | `40004 商品编码不能为空` | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `minAmount` | 采购起订量 | int | `1` | 请填写采购起订量；采购起订量必须是购买倍数的整数倍 | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `step` | 购买倍数 | int | `1` | 请填写每次点击加购盒数 | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `provDrugFactor` | 导单系数 | int | `1` | 请填写导单系数 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `appNameType` | app显示名称 | int | `3` | 请选择 APP 显示名称 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `unitPrice` | 单体采购价 | float | `5.72` | 请填写单体采购价 | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `autoSyncPrice` | 自动同步价格 | int | — | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `chainPrice` | 连锁采购价 | float | `5.72` | — | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `stockAvailable` | 活动库存 | int | `89` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `deliveryProviderId` | 配送商id | int | `` | 请填写数字 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `areaGroupId` | 业务商圈 | int | `` | — | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `storetypeGpId` | 供货对象 | int | `` | — | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `startdate` | 活动开始时间(提交) | str | `2026-11-27 16:19:18` | 请输入上架时间 | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `enddate` | 活动结束时间(提交) | str | `2026-12-24 16:19:29` | 请输入下架时间 | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `descExt` | 商品活动说明 | str | `` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `recommendedPrice` | 建议零售价 | str | `` | 请填写正整数 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `midPack` | 中包装数 | str | `1` | 请填写正整数 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `wholePack` | 整件数量 | str | `` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `validDate` | 有效期至 | str | `2028-06-04` | 请填写正确格式的日期 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `prodDate` | 生产日期 | str | `2026-06-05` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `batchId` | 批号 | str | `260601` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `order` | 商家店铺页排序 | int | `1000000` | 请填写数字 | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ |
| `isTop` | 推荐到橱窗 | int | `0` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `topOrder` | 橱窗排序 | int | `127` | — | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ |
| `canOpenSpecialTicket` | 可开特殊发票 | int | — | — | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ |
| `deliverAlone` | 开单组合 | int | `0` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `promotionType` | 促销分类 | int | `` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `tagList` | 优惠标签 | list | `0` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `joinScan` | — | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `customerType` | 活动可见范围 | int | `0` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `isRestrict` | 是否控销 | int | `0` | — | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `restrictGroupId` | 控销组id（控销商品必填） | int | — | 请选择控销组 | ✅ | ❌ | ✅ | ✅ | ❌ | ✅ |
| `maxAmountPerStore` | 单个药店采购上限 | str | `` | 请填写；请填写数字；单个药店采购上限必须≥采购起订量；必须是购买倍数的整数倍；`40003 单个药店采购上限不能小于5` | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `ifLimit` | 单店限购开关 | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `calculatePeriod` | 上限刷新周期 | int | `` | — | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `calculateBeginDate` | 上限启用时间 | int | `` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `logo` | 主图 | str | `` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `logoAudit` | — | str | `` | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmCertReplacePic1` | — | list | `[]` | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmCertCurrentPicList` | — | list | `[]` | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `picUrlList` | 详情图 | list | `[]` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `picsAudit` | — | list | `[]` | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `showDetail` | 商品图文展示 | str | `` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `checkExist` | 查重开关（1=查重询问 / 0=真提交；非最低参数集，见 scmzy_新上架.md §6） | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `docs` | 资质文档 | list | `[]` | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `commissonType` | — | int | — | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `tcmCommonName` | — | str | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmCnName` | — | str | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmFactoryName` | — | str | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmFactoryId(厂家id)` | — | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmProdPlace` | — | null | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmSpecification` | — | null | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmGrade` | — | str | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmKind` | — | str | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `unitAmt` | 单位数量 | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `munit` | 最小单位 | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmPack` | — | str | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `deliverType` | 配送方式 | int | — | — | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ |
| `warehouseCode` | 发货仓编码 | int | `<当前账号仓库code>` | 请填写数字 | ✅ | ❌ | ✅ | ✅ | ❌ | ✅ |
| `strictPrice` | 严格价格 | null | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmAreaType` | — | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmType` | — | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `agreeRiskyFlag` | 风险确认 | int | — | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `isTraceCode` | 追溯码 | int | `` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `manualSyncTraceCode` | — | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `changeTraceCode` | — | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `traceCodePicInfos` | — | list | `[]` | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `syncSameWs` | — | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `hasBarcode` | — | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `barcode` | 条形码 | str | `6937214200138` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `auditPicUrl` | 审核图 | str | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `imgUrlBarcode` | — | str | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmExeStandardId(执行标准id)` | — | null | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmSpecificationId(规格id)` | — | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmMassNum` | — | int | — | 请输入大于0的数；最多4位小数 | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmMassUnit` | — | str | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `approval` | 批准文号 | str | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `unitPrice1` | 价格档位1 | float | `5.72` | 请填写价格；请输入大于0的数字 | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `unitPrice2` | 价格档位2 | float | `5.72` | 请填写价格；请输入大于0的数字 | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `unitPrice3` | 价格档位3 | float | 本账号无此档 | — | ✅ | ❌ | ✅ | ✅ | ❌ | ✅ |
| `unitPrice4` | 价格档位4 | float | 本账号无此档 | — | ✅ | ❌ | ✅ | ✅ | ❌ | ✅ |
| `unitPrice5` | 价格档位5 | float | 本账号无此档 | — | ✅ | ❌ | ✅ | ✅ | ❌ | ✅ |
| `unitPrice6` | 价格档位6 | float | 本账号无此档 | — | ✅ | ❌ | ✅ | ✅ | ❌ | ✅ |
| `autoSyncStock` | 自动同步库存 | int | — | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `commisson1Amt1` | — | null | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `commisson2Amt1` | — | null | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `commisson2Amt2` | — | null | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `commisson3Amt1` | — | null | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `commisson3Amt2` | — | null | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `commisson3Amt3` | — | null | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `wholesaleId` | 活动id | int | — | — | ✅ | ❌ | ✅ | ❌ | ❌ | ❌ |
| `copyId` | 复制开关 | int | — | — | ❌ | ❌ | ✅ | ❌ | ❌ | ❌ |
| `isTcm` | 是否中药 | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `mode` | 提交模式 | str | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `wholesaleType` | 活动类型 | int | `4` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `id` | 活动id(源) | int | — | — | ✅ | ❌ | ✅ | ❌ | ❌ | ❌ |
| `drugId` | 商品id | int | — | `40003 商品ID不能为空` | ✅ | ❌ | ✅ | ❌ | ✅ | ✅ |
| `saleType` | — | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `oldData` | — | str | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `recType` | — | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `recomendPrice` | 建议零售价(拼写) | null | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `timeLimitsOn` | 限时开关 | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `unitPrice7` | 价格档位7 | float | `5.72` | 请填写价格；请输入大于0的数字 | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `unitPrice8` | 档位价（中文名由 `priceTypeName` 返回；本账号=KA价） | float | `5.72` | 请填写价格；请输入大于0的数字 | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `unitPrice9` | 档位价（中文名由 `priceTypeName` 返回；本账号=含税成本价） | float | `5.04` | 请填写价格；请输入大于0的数字 | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `cunitPrice` | 供乐药价（单体） | float | `0` | — | ❌ | ❌ | ❌ | ❌ | ✅ | ✅ |
| `cchainPrice` | 供乐药价（连锁） | float | `0` | — | ❌ | ❌ | ❌ | ❌ | ✅ | ✅ |
| `disPrice / disPrice2` | 优惠价（单品阶梯价） | float | — | 请填写 | ✅ | ✅ | ✅ | ❌ | ❌ | ✅ |
| `minCnt / minCnt2` | 促销起始数量 | int | — | 请填写 | ✅ | ✅ | ✅ | ❌ | ❌ | ✅ |
| `tagTitle` | 促销标题 | str | — | — | ✅ | ✅ | ✅ | ❌ | ❌ | ✅ |
| `tagDesc` | 促销描述 | str | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tagPicAudit` | 促销图审核态 | str | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `limitArea` | 区域 | array | — | — | ✅ | ✅ | ✅ | ❌ | ❌ | ✅ |
| `disType` | 阶梯价类型 | int | `1` | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `ifDisWs` | 是否设置阶梯价 | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |


### 校验逻辑（特价不可用券）

特价由 `SpecialPriceOnShelf` 壳组件设 `wholesaleType=4` 后渲染一口价组件，必填规则、控件状态、三种模式差异、服务端费率规则与一口价一致；新上架提交时 `wholesaleType=4`，字段集比一口价少 `linkFlag`/`operationFlag`。

**单品阶梯价**（路由 `编辑单品阶梯价`）：`disPrice` / `minCnt` 必填（动态名 `disPrice{N}` / `minCnt{N}`），`tagTitle` 无必填，`ifDisWs = minCnt && disPrice ? 1 : 0`；提交携带 `disType:1`，`tagPicAudit` 由图片上传回填；优惠价精度 2 位、起始数量精度 0。

**控件状态**：价格字段（`unitPrice` / `chainPrice` + `unitPrice{priceType}` 档位组，档位由 `getPriceTypes` 动态返回）编辑态禁用、复制态放开；`minAmount` / `step` / `stockAvailable` 编辑态禁用；`areaGroupId` / `storetypeGpId` / `isRestrict` / `warehouseCode` 编辑态禁用、复制态放开。改价转 PMS（`fastAdjustPriceBatch`）；单店上限下限 5。

## 赠品（`wholesaleType=10`）

接口 `POST /scm-goods/wholesaleDrug/addGiftWholesale` · 新上架 payload 共 99 键（含 6 个公共参数，业务字段 93 个）· `ex=GiftShelf` · 下表字段行覆盖全场景，多于新上架 payload 的行是编辑/复制特有或服务端默认值字段；查新上架只看「新上架必须传/可改」两列。

编辑页路由 `gift-shelf`，表单可见 21 个字段：①活动库存(禁用) ②活动数量总上限(`maxAmount`) ③有效期至 ④生产日期 ⑤批号 ⑥最小发货单位/整包装单位 ⑦app显示名称 ⑧商品编码 ⑨导单系数 ⑩开单组合 ⑪活动开始时间 ⑫活动结束时间 ⑬配送商 ⑭发货仓(禁用) ⑮建议零售价 ⑯中包装数 ⑰整件数量 ⑱条形码 ⑲上传图片 ⑳橱窗排序 ㉑追溯码。其余字段作为 `getWholesale` 隐藏字段原样回传。赠品 payload 不含 `unitPrice` / `chainPrice` / `minAmount`（赠品不独立定价）；`cunitPrice` / `cchainPrice` 恒为 `0` 且必须携带；档位价组 `unitPrice{priceType}` 字段存在但值为空（档位由 `getPriceTypes` 动态返回）。下表为 payload 业务字段全集。

| 字段参数 | 中文名称 | 类型 | 示例值 | 必填/缺报错 | 编辑必须传 | 编辑可改 | 复制必须传 | 复制可改 | 新上架必须传 | 新上架可改 |
|---|---|---|---|---|---|---|---|---|---|---|
| `specification` | 规格 | str | — | 请填写规格/包装 | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `unit` | 单位 | str | `` | 请选择最小发货单位/整包装单位 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `provDrugCode` | 商品编码 | str | `SP0253193` | `40004 商品编码不能为空` | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `minAmount` | 采购起订量 | int | `1` | — | ✅ | ❌ | ✅ | ✅ | ❌ | ❌ |
| `step` | 购买倍数 | int | `1` | 请填写每次点击加购盒数 | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `maxAmount` | 活动数量总上限（赠品特有） | int | `100` | 请填写 | ❌ | ❌ | ❌ | ❌ | ✅ | ✅ |
| `provDrugFactor` | 导单系数 | int | `1` | 请填写导单系数 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `appNameType` | app显示名称 | int | `3` | 请选择 APP 显示名称 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `unitPrice` | 单体采购价（赠品不传） | float | `0` | — | ✅ | ❌ | ✅ | ✅ | ❌ | ❌ |
| `autoSyncPrice` | 自动同步价格 | int | `1` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `chainPrice` | 连锁采购价（赠品不传） | float | `0` | — | ✅ | ❌ | ✅ | ✅ | ❌ | ❌ |
| `stockAvailable` | 活动库存 | int | `460` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `deliveryProviderId` | 配送商id | int | `` | 请填写数字 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `areaGroupId` | 业务商圈（与主商品相同） | int | `` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `storetypeGpId` | 供货对象（与主商品相同） | int | `` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `startdate` | 活动开始时间(提交) | str | `2026-11-27 16:19:18` | 请输入上架时间 | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `enddate` | 活动结束时间(提交) | str | `2026-12-24 16:19:29` | 请输入下架时间 | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `descExt` | 商品活动说明 | str | `` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `recommendedPrice` | 建议零售价 | str | `` | 请填写正整数 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `midPack` | 中包装数 | str | `1` | 请填写正整数 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `wholePack` | 整件数量 | str | `` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `validDate` | 有效期至 | str | `2028-06-04` | 请填写正确格式的日期 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `prodDate` | 生产日期 | str | `2026-06-05` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `batchId` | 批号 | str | `260601` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `order` | 商家店铺页排序 | int | `1000000` | 请填写数字 | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ |
| `isTop` | 推荐到橱窗 | int | `0` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `topOrder` | 橱窗排序 | int | `127` | — | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ |
| `canOpenSpecialTicket` | 可开特殊发票 | int | — | — | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ |
| `deliverAlone` | 开单组合 | int | `0` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `promotionType` | 促销分类 | int | `` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `tagList` | 优惠标签 | list | `0` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `joinScan` | — | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `customerType` | 活动可见范围 | int | `0` | — | ✅ | ✅ | ✅ | ❌ | ✅ | ✅ |
| `isRestrict` | 是否控销 | int | `0` | — | ✅ | ❌ | ✅ | ✅ | ✅ | ❌ |
| `restrictGroupId` | 控销组id（控销商品必填） | int | — | 请选择控销组 | ✅ | ❌ | ✅ | ✅ | ❌ | ✅ |
| `maxAmountPerStore` | 单个药店采购上限 | str | `` | 请填写；请填写数字；单个药店采购上限必须≥采购起订量；必须是购买倍数的整数倍；`40003 单个药店采购上限不能小于5` | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `ifLimit` | 单店限购开关 | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `calculatePeriod` | 上限刷新周期 | int | `` | — | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| `calculateBeginDate` | 上限启用时间 | int | `` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `logo` | 主图 | str | `` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `logoAudit` | — | str | `` | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmCertReplacePic1` | — | list | `[]` | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmCertCurrentPicList` | — | list | `[]` | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `picUrlList` | 详情图 | list | `[]` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `picsAudit` | — | list | `[]` | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `showDetail` | 商品图文展示 | str | `` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `checkExist` | 查重开关（1=直接创建(赠品例外) / 0=真提交；非最低参数集，见 scmzy_新上架.md §6） | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `docs` | 资质文档 | list | `[]` | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `commissonType` | — | int | — | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `tcmCommonName` | — | str | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmCnName` | — | str | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmFactoryName` | — | str | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmFactoryId(厂家id)` | — | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmProdPlace` | — | null | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmSpecification` | — | null | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmGrade` | — | str | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmKind` | — | str | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `unitAmt` | 单位数量 | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `munit` | 最小单位 | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmPack` | — | str | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `deliverType` | 配送方式 | int | — | — | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ |
| `warehouseCode` | 发货仓编码 | int | `<当前账号仓库code>` | 请填写数字 | ✅ | ❌ | ✅ | ✅ | ❌ | ❌ |
| `strictPrice` | 严格价格 | null | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmAreaType` | — | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmType` | — | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `agreeRiskyFlag` | 风险确认 | int | — | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `isTraceCode` | 追溯码 | int | `` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `manualSyncTraceCode` | — | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `changeTraceCode` | — | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `traceCodePicInfos` | — | list | `[]` | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `syncSameWs` | — | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `hasBarcode` | — | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `barcode` | 条形码 | str | `6937214200138` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `auditPicUrl` | 审核图 | str | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `imgUrlBarcode` | — | str | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmExeStandardId(执行标准id)` | — | null | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmSpecificationId(规格id)` | — | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmMassNum` | — | int | — | 请输入大于0的数；最多4位小数 | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmMassUnit` | — | str | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `approval` | 批准文号 | str | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `unitPrice1` | 价格档位1 | float | `null` | — | ✅ | ❌ | ✅ | ✅ | ❌ | ❌ |
| `unitPrice2` | 价格档位2 | float | `null` | — | ✅ | ❌ | ✅ | ✅ | ❌ | ❌ |
| `unitPrice3` | 价格档位3 | float | `null` | — | ✅ | ❌ | ✅ | ✅ | ❌ | ❌ |
| `unitPrice4` | 价格档位4 | float | `null` | — | ✅ | ❌ | ✅ | ✅ | ❌ | ❌ |
| `unitPrice5` | 价格档位5 | float | `null` | — | ✅ | ❌ | ✅ | ✅ | ❌ | ❌ |
| `unitPrice6` | 价格档位6 | float | `null` | — | ✅ | ❌ | ✅ | ✅ | ❌ | ❌ |
| `autoSyncStock` | 自动同步库存 | int | — | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `commisson1Amt1` | — | null | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `commisson2Amt1` | — | null | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `commisson2Amt2` | — | null | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `commisson3Amt1` | — | null | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `commisson3Amt2` | — | null | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `commisson3Amt3` | — | null | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `wholesaleId` | 活动id | int | — | — | ✅ | ❌ | ✅ | ❌ | ❌ | ❌ |
| `copyId` | 复制开关 | int | — | — | ❌ | ❌ | ✅ | ❌ | ❌ | ❌ |
| `isTcm` | 是否中药 | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `mode` | 提交模式 | str | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `wholesaleType` | 活动类型 | int | `10` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `id` | 活动id(源) | int | — | — | ✅ | ❌ | ✅ | ❌ | ❌ | ❌ |
| `drugId` | 商品id | int | — | `40003 商品ID不能为空` | ✅ | ❌ | ✅ | ❌ | ✅ | ✅ |
| `saleType` | — | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `oldData` | — | str | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `recType` | — | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `recomendPrice` | 建议零售价(拼写) | null | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `timeLimitsOn` | 限时开关 | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `unitPrice7` | 价格档位7 | float | `null` | — | ✅ | ❌ | ✅ | ✅ | ❌ | ❌ |
| `unitPrice8` | 档位价（中文名由 `priceTypeName` 返回；本账号=KA价） | float | `null` | — | ✅ | ❌ | ✅ | ✅ | ❌ | ❌ |
| `unitPrice9` | 档位价（中文名由 `priceTypeName` 返回；本账号=含税成本价） | float | `null` | — | ✅ | ❌ | ✅ | ✅ | ❌ | ❌ |
| `cunitPrice` | 供乐药价（单体） | float | `0` | — | ❌ | ❌ | ❌ | ❌ | ✅ | ✅ |
| `cchainPrice` | 供乐药价（连锁） | float | `0` | — | ❌ | ❌ | ❌ | ❌ | ✅ | ✅ |


### 校验逻辑（赠品）

赠品复用一口价组件并注入 `isGift=true`。必填规则、validator 与一口价一致；差异：APP 名称自动加【赠品】前缀；`areaGroupId` / `storetypeGpId` 固定「与主商品相同」且禁用；提交接口改为 `/scm-goods/wholesaleDrug/addGiftWholesale`。

**控件状态**：价格字段（`unitPrice` / `chainPrice` + `unitPrice{priceType}` 档位组，档位由 `getPriceTypes` 动态返回）编辑态禁用、复制态放开；`minAmount` / `step` / `stockAvailable` 编辑态禁用；`isRestrict` / `warehouseCode` 编辑态禁用、复制态放开；`provDrugFactor` / `appNameType` / `provDrugCode` / `deliverAlone` / `deliveryProviderId` / `customerType` / `descExt` / `recommendedPrice` / `midPack` / `barcode` / `tagList` / `promotionType` / `order` / `isTop` 编辑态放开。

**套餐分支**：`isGiftPackage=true` 时跳过套餐价格校验；改价转 PMS（`fastAdjustPriceBatch`）；单店上限下限 5。

## 普通拼团（`wholesaleType=7`）

接口 `addToGroupWs`（对应前端组件）· 32 字段 · 拼团不能作为复制目标

| 字段参数 | 中文名称 | 类型 | 示例值 | 必填/缺报错 | 编辑必须传 | 编辑可改 | 复制必须传 | 复制可改 | 新上架必须传 | 新上架可改 |
|---|---|---|---|---|---|---|---|---|---|---|
| `unit` | 最小发货单位/整包装单位 | str | `` | 请选择 | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `appNameType` | app显示名称 | int | `3` | 选择 | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `provDrugCode` | 商品编码 | str | `SP0253193` | `40004 商品编码不能为空` | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `provDrugFactor` | 导单系数 | float | `1` | — | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `deliverType` | 选择进口物流方式 | int | — | 请选择 | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `deliverAlone` | 开单组合 | int | `0` | 请选择 | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `beginDate` | 拼团上架时间 | 时间戳 | — | 日期格式校验 | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `endDate` | 拼团下架时间 | 时间戳 | — | 日期格式校验 | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `deliveryProviderId` | 配送商 | int | `` | — | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `warehouseCode` | 发货仓 | int | `<当前账号仓库code>` | — | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `areaGroupId` | 业务商圈 | int | `` | — | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `storetypeGpId` | 供货对象 | int | `` | 请选择 | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `customerType` | 活动可见范围 | int | `0` | — | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `virtualType` | 是否设置虚拟供应商 | int | — | 请选择 | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `restrictGroupId` | 选择控销组 | int | — | 请选择 | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `isShowLimit` | 是否仅显示在拼团列表 | int | — | 请选择 | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `unitPrice` | 成团价 | float | `5.72` | 请填写；请填写大于0的数；补贴中活动仅可改低成团价 | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `oldPrice` | 原价 | float | `` | — | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `originalUnitPrice` | 上架原成团价 | float | — | 请填写；补贴中活动仅可改低上架原成团价 | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `minAmount` | 起拼数量 | int | `1` | — | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `step` | 购买倍数 | int | `1` | — | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `manualSyncStock` | 是否同步库存 | int | — | 请选择 | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `validDate` | 有效期至 | str | `2028-06-04` | 请填写正确格式的日期；有效期不足90天 | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `maxAmount` | 采购总上限 | int | — | 请填写 | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `maxAmountPerStore` | 单店采购上限 | int | `` | 请填写；单店采购上限必须是购买倍数的整数倍；`40003 单个药店采购上限不能小于5` | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `ifDisWs` | 是否设置阶梯价 | int | — | 请选择 | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `minCnt / minCnt2 / minCnt3` | 促销起始量1~3 | int | — | 补贴中活动仅可改低阶梯数量和价格 | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `disPrice / disPrice2 / disPrice3` | 阶梯价1~3 | float | — | 价格区间校验器 | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `originalDisPrice / 2 / 3` | 上架原阶梯价1~3 | float | — | 补贴中活动仅可改低阶梯数量和价格 | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `wsDisTag` | 阶梯价配置对象 | object | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `canEditMinCnt` | 阶梯数量可改标记 | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `fromBulkOrderQuotation` | 批量报价单来源 | boolean | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |


### 校验逻辑（普通拼团）

**复制相关**：复制对话框只有 `一口价 / 不可用券 / 批购包邮 / 赠品` 四个目标，没有拼团；拼团行的操作列无「复制」按钮，复制列全 `❌`。

**前端必填规则**：

| 字段 | 必填 | 提示 |
|---|---|---|
| `unit` | ✅ | 请选择 |
| `appNameType` | ✅ | 选择 |
| `provDrugCode` | ✅ | 商品编码不能为空（叠加外部校验器） |
| `beginDate` / `endDate` | ✅ | 日期格式校验（时间戳转换） |
| `deliverType` / `deliverAlone` | ✅ | 请选择 |
| `areaGroupId` / `storetypeGpId` | ✅ | 请选择 |
| `virtualType` | ✅ | 请选择 |
| `restrictGroupId` | ✅ | 请选择 |
| `isShowLimit` | ✅ | 请选择 |
| `unitPrice` | ✅ | 请填写 / 请填写大于0的数 / 补贴中活动仅可改低成团价 |
| `originalUnitPrice` | ✅ | 请填写 / 补贴中活动仅可改低上架原成团价 |
| `manualSyncStock` | ✅ | 请选择 |
| `maxAmount` | ✅ | 请填写 |
| `maxAmountPerStore` | 条件（非"不限"） | 请填写 / 单店采购上限必须是购买倍数的整数倍 |
| `ifDisWs` | ✅ | 请选择 |
| `validDate` | 条件 | 请填写正确格式的日期 / 有效期不足90天 |

**成团价字段**：拼团成团价的字段名就是 `unitPrice`，不存在 `groupPrice`。

**控件状态**：发货仓在编辑态禁用；`minCnt{N}` 需 `canEditMinCnt` 才可改；补贴中及审核中价格/日期禁用；阶梯价补贴中仅可改低阶梯数量和价格；`fromBulkOrderQuotation=true` 时几乎全表禁用。单店上限下限 5，<5 返回 `40003 单个药店采购上限不能小于5`。

## 诊所拼团（`wholesaleType=71`）

接口 `POST /scm-goods/clinicGroup/addToClinicGroupWs` · 37 字段 · 拼团不能作为复制目标

| 字段参数 | 中文名称 | 类型 | 示例值 | 必填/缺报错 | 编辑必须传 | 编辑可改 | 复制必须传 | 复制可改 | 新上架必须传 | 新上架可改 |
|---|---|---|---|---|---|---|---|---|---|---|
| `unit` | 最小发货单位/整包装单位 | str | `` | 请选择 | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `provDrugCode` | 商品编码 | str | `SP0253193` | `40004 商品编码不能为空` | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `provDrugFactor` | 导单系数 | float | `1` | — | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `deliverType` | 选择进口物流方式 | int | — | 请选择 | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `deliverAlone` | 开单组合 | int | `0` | 请选择 | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `oldPrice` | 原价 | float | `` | 原价不可低于成团价 | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `originalUnitPrice` | 上架原成团价 | float | — | 请填写；补贴中活动仅可改低上架原成团价 | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `unitPrice` | 成团价 | float | `5.72` | 请填写；请填写大于0的数 | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `minAmount` | 起拼数量 | int | `1` | 请填写；采购起订量必须是每次点击加购盒数的整数倍 | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `step` | 购买倍数 | int | `1` | — | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `manualSyncStock` | 是否同步库存 | int | — | 请选择 | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `validDate` | 有效期至 | str | `2028-06-04` | 请填写；请填写正确格式的日期；有效期不足90天 | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `prodDate` | 生产日期 | str | `2026-06-05` | 条件必填 | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `batchId` | 批号 | str | `260601` | — | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `maxAmount` | 采购总上限 | int | — | 请选择 | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `maxAmountPerStore` | 单店采购上限 | int | `` | 请填写；单店采购上限必须是购买倍数的整数倍；`40003 单个药店采购上限不能小于5` | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `calculatePeriod` | 上限刷新周期 | int | `` | — | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `calculateBeginDate` | 上限启用时间 | int | `` | — | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `ifDisWs` | 是否设置阶梯价 | int | — | 请选择 | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `minCnt / minCnt2 / minCnt3` | 促销起始量1~3 | int | — | 补贴中活动仅可改低阶梯数量和价格 | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `originalDisPrice / 2 / 3` | 上架原阶梯价1~3 | float | — | 补贴中活动仅可改低阶梯数量和价格 | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `disPrice / disPrice2 / disPrice3` | 阶梯价1~3 | float | — | 价格区间校验器 | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `deliveryProviderId` | 配送商 | int | `` | — | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `warehouseCode` | 发货仓 | int | `<当前账号仓库code>` | — | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `areaGroupId` | 业务商圈 | int | `` | 请选择 | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `storetypeGpId` | 供货对象 | int | `` | 请选择 | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `customerType` | 活动可见范围 | int | `0` | — | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `virtualType` | 是否设置虚拟供应商 | int | — | 请选择 | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `isRestrict` | 是否控销 | int | `0` | — | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `restrictGroupId` | 选择控销组 | int | — | 请选择 | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `isShowLimit` | 是否仅显示在拼团列表 | int | — | 请选择 | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `descExt` | 商品活动说明 | str | `` | — | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `canOpenSpecialTicket` | 可开特殊发票 | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `drecordNo` | 记录号 | str | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `order` | app普通列表排序 | int | `1000000` | — | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `customBeginDate / customEndDate` | 拼团上架/下架时间 | str | — | — | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| `themeId` | 主题id | int | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |


### 校验逻辑（诊所拼团）

**复制相关**：复制对话框只有 `一口价 / 不可用券 / 批购包邮 / 赠品` 四个目标，没有诊所拼团；诊所拼团行的操作列无「复制」按钮，复制列全 `❌`。模式白名单为 `edit / add / copy / show`，默认 `edit`。

**前端必填规则**：

| 字段 | 必填 | 提示 / 校验 |
|---|---|---|
| `unit` | ✅ | 请选择 |
| `provDrugCode` | ✅ | 商品编码不能为空（叠加外部校验器） |
| `deliverType` / `deliverAlone` | ✅ | 请选择 |
| `oldPrice` | 校验器 | 原价不可低于成团价 |
| `originalUnitPrice` | ✅ | 请填写 / 补贴中活动仅可改低上架原成团价 |
| `unitPrice` | ✅ | 请填写 / 请填写大于0的数（价格区间校验器另行承担补贴限制） |
| `minAmount` | ✅ | 请填写 / 采购起订量必须是每次点击加购盒数的整数倍 |
| `manualSyncStock` | ✅ | 请选择 |
| `validDate` | 条件 | 请填写 / 请填写正确格式的日期 / 有效期不足90天 |
| `prodDate` | 条件 | 必填（按商品决定） |
| `maxAmount` | ✅ | 请选择 |
| `maxAmountPerStore` | 条件（非"不限"） | 请填写 / 单店采购上限必须是购买倍数的整数倍 |
| `ifDisWs` | ✅ | 请选择 |
| `areaGroupId` / `storetypeGpId` | ✅ | 请选择 |
| `virtualType` | ✅ | 请选择 |
| `restrictGroupId` | ✅ | 请选择 |
| `isShowLimit` | ✅ | 请选择 |

**控件状态**：`canEdit` / 补贴中 / 审核中 / `isGlobal` / `isDisableRestrict` / `whiteLabelRestrictGroupId` 共同决定禁用。`warehouseCode` 在编辑态禁用；`minCnt{N}` / `disPrice{N}` 受 `canEdit` 与补贴中限制；`isRestrict` 在 `isDisableRestrict===1` 或白牌控销组有值时禁用。`themeInfo.id===1886` 时才显示「拼团上架时间 / 拼团下架时间」，控件绑定 `customBeginDate` / `customEndDate`，字段本身无 `name` / `rules`。`customerType` 在 `customerTypeTheme` 有值时禁用。

**成团价字段**：诊所拼团成团价的字段名就是 `unitPrice`，不存在 `groupPrice`；「支装单价」为只读展示值，由 `unitPrice / midPackAmount` 反算。单店上限下限 5，<5 返回 `40003 单个药店采购上限不能小于5`。

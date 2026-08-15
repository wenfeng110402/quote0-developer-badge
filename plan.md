# Badge 固件开发 Plan

> 状态说明：本文档同时包含“已确认硬件事实”和“未来规划”。只有标记为“已确认”的内容可以作为当前固件实现依据；“未验证”内容不能视为实际连线。

## 0) 当前明确目标

### 近期目标

- [x] 确认 ESP32-C3 DevKitM-1 可以正常烧录固件
- [x] 确认屏幕为 GDEY0266Z90 / SSD1680 / 2.66 寸三色屏
- [x] 确认使用 GxEPD2 的 `GxEPD2_266c` 驱动
- [x] 按硬件图固定墨水屏 GPIO 映射
- [x] 完成一次稳定的全屏刷新测试
- [x] 加入黑白图片转换和误差扩散抖动工具
- [x] 完成个人名片文字模板：左上角 `/PROFILE`，右下角 `X.ss02`
- [x] 使用电脑端栅格化生成个人名片位图，避免设备端字体失真
- [x] 加入中文姓名 `叶文峰` 和底部信息 `15Years | Full Stack`
- [x] 删除个人名片外框和分割线，确定当前最终版式

### 已冻结功能：个人名片

个人名片已经定稿，内容和版式保持纯离线固定，但它仍然是轮换页面之一。后续开发不得修改其版式和内容：`/PROFILE`、`叶文峰`、`15Years | Full Stack`、右下角 `X.ss02`。

### 页面轮换总规则

以下四类页面都要持续轮换：

1. 个人名片：固定离线内容，正常参与轮换。
2. GitHub 状态：联网时更新；断网时使用离线前最后一次有效数据，但轮换频率降低为正常频率的 1/10。
3. 每日名言：从本地 365 句名言中轮换，联网后可更新名言数据。
4. 高考倒计时：显示“高考还有：”和中间的大号剩余天数，持续参与轮换。

轮换调度器负责页面切换；页面内容来源和联网策略不能改变页面是否参与轮换。

### 下一阶段：本地数据与离线显示

- [ ] 定义统一页面类型和轮换调度器
- [ ] 定义每日名言数据结构
- [ ] 定义 GitHub 状态数据结构和最后有效缓存
- [ ] 定义高考倒计时页面及日期计算
- [ ] 使用 LittleFS 或固件资源区保存每日名言
- [ ] 实现每日名言页面的离线显示
- [ ] 名言数据缺失或损坏时回退到内置默认名言
- [ ] 实现四类页面持续轮换
- [ ] 实现离线 GitHub 页面降频到正常频率的 1/10

### 名言模板设计

- [ ] 实现名言模板：左上角两个大型浅灰引号，下面显示名言正文
- [ ] 名言正文使用设备端字体和自动换行渲染
- [ ] 365 句名言作为独立数据，不与模板位图绑定
- [ ] 优先将 365 句名言存入 LittleFS 或固件资源区，联网后再更新缓存
- [ ] 无网络或名言数据损坏时，回退到内置默认名言
- [ ] 当前 SSD1680 三色屏没有真正的灰色通道，浅灰引号使用黑白稀疏抖动模拟

### 名言模板目标布局

```text
    ““

    Quote text wraps automatically across the available width.
    Quote text continues on the next line when needed.
```

模板由设备端代码渲染，名言内容作为数据填充。这样 365 句名言可以共用同一个模板，并支持离线显示。名言页面与其他三类页面一样持续参与轮换。

### 高考倒计时模板

```text
高考还有：

    123
```

- 左上角显示固定文字 `高考还有：`
- 页面中部显示大号剩余天数
- 天数根据目标日期计算，不依赖网络
- 目标日期和倒计时页面持续参与轮换

### 最终目标

构建一个可靠的 Quote/0 开发者徽章固件：设备能够使用本地模板显示开发者信息，之后再逐步加入图片、网络同步、配置保存和低功耗功能。任何新功能都不能破坏基础墨水屏刷新。

### 图片处理约定（可选功能，当前模板不显示图片）

- 图片功能只输出黑白，不使用三色屏的红色平面。
- `tools/convert_image.py` 将输入图片按比例缩放到 `296 x 152` 屏幕区域，居中放置。
- 图片先转为灰度，再使用 Floyd-Steinberg 误差扩散抖动转换为 1 bit 黑白位图。
- 生成的固件资源为 `src/badge_image.h`，需要时由模板使用 `drawBitmap` 显示。
- 更新图片时运行：`python tools/convert_image.py input.jpg src/badge_image.h`。
- `Orbix-Regular.ttf` 是内置字体源文件；`tools/convert_font.py` 将其转换为 `src/orbix_font.h`。
- 模板中的 `/PROFILE` 使用 Orbix 常规字形，右下角大写 `X` 使用字体的 `ss02` 变体（`X.ss02`）。
- 当前名片使用 `tools/convert_card.py` 在电脑端直接栅格化 Orbix 字体，生成 `src/profile_card.h`；ESP32 只显示位图，不再运行字体排版。
- 中文姓名使用 macOS `STHeiti Medium.ttc` 栅格化，避免设备端缺少中文字库。

### 当前验收标准

1. 上电后 GPIO20 为 HIGH，墨水屏完成初始化。
2. 屏幕使用 GPIO10/7 进行 SPI 通信，并完成一次全窗口刷新。
3. 屏幕显示轮换中的当前页面后进入休眠，GPIO20 关闭。
4. 串口以 115200 baud 输出初始化进度，失败时能定位在供电、初始化或刷新阶段。

### 每日名言页面验收标准

1. 断网或未配置 Wi-Fi 时，设备仍能显示本地每日名言。
2. 名言数据缺失或损坏时，设备回退到内置默认名言，不显示空白页面。
3. 个人名片、GitHub 状态、每日名言、高考倒计时四类页面都持续参与轮换。
4. 断网时 GitHub 使用最后一次有效数据，并以正常轮换频率的 1/10 显示。
5. 名言数据更新不改变已验证的 GPIO、供电和墨水屏刷新流程。

## 1) 引脚定义清单（真实代码提取）

### 墨水屏 SPI 引脚（已确认）

| 信号 | GPIO | 方向 | 说明 |
|------|------|------|------|
| SCK | 10 | 输出 | SPI 时钟 |
| MOSI | 7 | 输出 | SPI 数据（单向，无 MISO） |
| CS | 6 | 输出 | 片选 |
| DC | 5 | 输出 | 数据/命令选择 |
| RST | 4 | 输出 | 硬件复位 |
| BUSY | 3 | 输入 | 忙信号 |
| VIN | 20 | 电源 | 墨水屏供电 |

**当前屏幕型号：** GDEY0266Z90，SSD1680，2.66 寸，三色（黑/白/红），152 x 296 像素。

**当前软件实现：** `src/main.cpp` 使用 GxEPD2 1.6.9 的 `GxEPD2_266c`，通过 `SPI.begin(10, -1, 7, 6)` 显式配置 SPI。GxEPD2 的显示对象仍使用 CS/DC/RST/BUSY 四个控制引脚构造。

GPIO3-6 虽然属于 ESP32-C3 的敏感调试/USB 相关引脚范围，但硬件图明确将它们分配给墨水屏；当前项目以硬件图为准，不再把 JTAG 冲突当作已确认故障原因。

### 其他电源相关 GPIO（部分已确认，功能尚未接入）

| 信号 | 建议 GPIO | 说明 |
|------|-----------|------|
| VBUS detect | GPIO0 | 已由硬件图确认，当前固件尚未读取 |
| Battery voltage sample | GPIO1（ADC） | 已由硬件图确认，当前固件尚未读取 |
| CHG_STAT | GPIO2 | 未由当前硬件图确认 |
| PWR_EN | GPIO21 | 未由当前硬件图确认 |
| PMIC_SDA | GPIO8 | 未由当前硬件图确认 |
| PMIC_SCL | GPIO9 | 未由当前硬件图确认 |

### 按键 / LED / 扩展 IO（未验证）

| 信号 | 建议 GPIO | 说明 |
|------|-----------|------|
| BTN_NEXT | GPIO0 | 下一页/确认（Boot 键，需注意启动模式） |
| BTN_PREV | GPIO1 | 上一页（与 BAT_ADC 复用需硬件设计确认） |
| LED_STATUS | GPIO21 | 状态指示 LED |
| LED_WIFI | GPIO22 | Wi-Fi 状态指示 |

### PMIC / 充电芯片（待新增）

| 芯片 | I2C 地址 | 说明 |
|------|----------|------|
| AXP2101 | 0x34 | 推荐，支持 I2C 配置 |
| IP5306 | 0x75 | 常见于低功耗方案 |

### 宏定义位置与配置文件路径

| 宏/配置 | 文件路径 | 行号/说明 |
|----------|----------|-----------|
| `FRAME_BYTES` | `quote0-desktop-status/firmware/src/frame_client.h:10` | `5624` |
| `IMAGE_BYTES` | `quote0-desktop-status/firmware/src/image_store.h` | `UC8251D_BUFFER_SIZE` |
| `CFG_SSID_MAX` | `quote0-desktop-status/firmware/src/config_store.h:5` | `32` |
| `CFG_PASS_MAX` | `quote0-desktop-status/firmware/src/config_store.h:6` | `64` |
| `CFG_HOST_MAX` | `quote0-desktop-status/firmware/src/config_store.h:7` | `64` |
| `CFG_WIFI_MAX` | `quote0-desktop-status/firmware/src/config_store.h:8` | `4` |
| `DISCOVER_UDP_PORT` | `quote0-desktop-status/firmware/src/discover.h:9` | `18787` |
| PlatformIO 配置 | `quote0-developer-badge/platformio.ini` | ESP32-C3, Arduino, 4MB Flash |
| 分区表 | `quote0-desktop-status/firmware/partitions.csv` | NVS 0x9000, PHY 0x19000, APP 0x20000 |

---

## 2) 后台设置字段与默认值清单

### 数据结构定义（C struct）

```c
// badge_config.h
#define BADGE_SCHEMA_VERSION 1
#define BADGE_WIFI_MAX       4
#define BADGE_TEMPLATE_MAX   4
#define BADGE_TAG_MAX        8
#define BADGE_TAG_LEN        32
#define BADGE_NAME_LEN       64
#define BADGE_BIO_LEN        256
#define BADGE_URL_LEN        128

typedef struct {
    char ssid[CFG_SSID_MAX];
    char pass[CFG_PASS_MAX];
    uint8_t priority;        // 0=highest
    uint8_t auto_connect;    // 1=auto
} wifi_cred_v2_t;

typedef struct {
    char name[BADGE_NAME_LEN];
    char title[BADGE_NAME_LEN];
    char bio[BADGE_BIO_LEN];
    char avatar_url[BADGE_URL_LEN];
    char tags[BADGE_TAG_MAX][BADGE_TAG_LEN];
    uint8_t tag_count;
} local_profile_t;

typedef struct {
    uint32_t data_version;   // BadgeData 版本号
    char source[32];         // "github" / "hackclub" / "local"
    uint32_t fetched_at;     // Unix 时间戳
    uint32_t expires_at;     // 过期时间
    uint8_t valid;           // 1=有效
} remote_data_meta_t;

typedef struct {
    remote_data_meta_t meta;
    char display_name[BADGE_NAME_LEN];
    char status_text[BADGE_BIO_LEN];
    uint32_t repo_count;
    uint32_t commit_count;
    uint32_t stars;
} badge_remote_data_t;

typedef struct {
    uint8_t enabled;
    uint8_t order;           // 轮换顺序
    uint8_t refresh_mode;    // 0=partial, 1=full
} template_config_t;

typedef struct {
    uint8_t enabled;         // 1=启用自动更新
    uint32_t interval_hours; // 默认 24
    uint8_t only_on_wifi;    // 1=仅 Wi-Fi 时更新
} sync_policy_t;

typedef struct {
    uint8_t mode;            // 0=balanced, 1=performance, 2=power_save
    uint8_t deep_sleep_sec;  // 空闲后进入 DeepSleep 的秒数
    uint8_t low_battery_pause_sync; // 1=低电暂停同步
    uint16_t low_battery_threshold_mv; // 默认 3300mV
} power_policy_t;

typedef struct {
    uint8_t rotation_interval_min; // 默认 5 分钟
    uint8_t current_template;      // 当前展示模板索引
    uint8_t manual_override;       // 1=用户手动锁定
} display_policy_t;

typedef struct {
    uint32_t schema_version;  // 默认 BADGE_SCHEMA_VERSION
    wifi_cred_v2_t wifis[BADGE_WIFI_MAX];
    uint8_t wifi_count;
    local_profile_t profile;
    badge_remote_data_t remote;
    sync_policy_t sync;
    display_policy_t display;
    power_policy_t power;
    template_config_t templates[BADGE_TEMPLATE_MAX];
    uint8_t template_count;
    char admin_hash[64];     // 管理员密码哈希
    uint8_t has_admin;
} badge_config_t;
```

### 默认值汇总

| 字段 | 默认值 | 说明 |
|------|--------|------|
| `schema_version` | `1` | 配置版本 |
| `wifi_count` | `0` | 首次启动进入 AP 配网 |
| `sync.interval_hours` | `24` | 每日一次 |
| `sync.enabled` | `1` | 默认启用 |
| `sync.only_on_wifi` | `1` | 仅 Wi-Fi 时同步 |
| `display.rotation_interval_min` | `5` | 默认 5 分钟轮换 |
| `display.current_template` | `0` | 第一个模板 |
| `power.mode` | `0` | balanced |
| `power.deep_sleep_sec` | `300` | 5 分钟无操作后睡眠 |
| `power.low_battery_threshold_mv` | `3300` | 3.3V |
| `templates[0].enabled` | `1` | 默认模板启用 |
| `templates[0].refresh_mode` | `0` | 局刷 |

---

## 3) Wi-Fi 策略与每日更新策略

### Wi-Fi 策略

```
状态机：
  DISCONNECTED → SCANNING → CONNECTING → CONNECTED
       ↑                                      |
       └──────── DISCONNECTED ←───────────────┘
```

**多 Wi-Fi 策略：**
- 保存最多 `BADGE_WIFI_MAX`（4）个 SSID
- 每个 SSID 带 `priority` 字段，按优先级连接
- 连接失败后按优先级轮换，每 6 次重试切换下一个
- 记录 `last_success_ssid`，下次优先尝试

**AP 配网流程：**
1. 首次启动或 NVS 无 Wi-Fi 配置 → 启动 SoftAP（SSID: `Badge-Setup-XXXX`）
2. 用户连接后访问 `192.168.4.1` 进入配网页
3. 提交 Wi-Fi 信息后保存到 NVS，重启 STA 模式
4. 后续启动自动连接已知 Wi-Fi

**每日更新策略：**

```
触发条件：
  1. Wi-Fi 已连接
  2. 距离上次成功同步 >= 24h
  3. 电量 > low_battery_threshold_mv
  4. sync.enabled == 1

执行流程：
  NTP 校时 → 检查是否在更新窗口内 → 拉取远端数据 → 更新 BadgeData → 保存 NVS → 刷新显示

失败处理：
  指数退避重试（1h → 2h → 4h → 8h → 24h）
  记录 last_fail_time，避免频繁重试
  不影响当前显示内容
```

---

## 4) 电源管理状态机

```
                    ┌─────────────┐
                    │   ACTIVE    │ ← 联网/渲染/用户交互
                    └──────┬──────┘
                           │ 空闲超时（deep_sleep_sec）
                           ▼
                    ┌─────────────┐
                    │    IDLE     │ ← 短待机，保持 Wi-Fi 扫描
                    └──────┬──────┘
                           │ 继续空闲 / 低电量
                           ▼
                    ┌─────────────┐
                    │  DEEP_SLEEP │ ← 仅 RTC 唤醒
                    └──────┬──────┘
                           │ 定时器/按键唤醒
                           └────────────→ ACTIVE
```

**唤醒源：**
- `RTC_TIMER`：轮换间隔（5 分钟）、更新检查（24h）
- `GPIO`：按键唤醒（BTN_NEXT/BTN_PREV）
- `UART`：USB 调试命令

**省电原则：**
- 非必要时关闭 Wi-Fi（`esp_wifi_stop()`）
- 展示内容不变时避免重复刷新
- 同步与渲染任务分时执行
- 低电量时降低刷新频率（`rotation_interval_min` ×2）

---

## 5) 最小可运行版本（MVP）开发计划

### Week 1：硬件基础 + 显示系统
- [ ] 移植现有 `uc8251d_minimal` 驱动到新项目
- [ ] 实现基础帧缓冲区管理
- [ ] 实现内置模板渲染（开发者信息页）
- [ ] 验证墨水屏 SPI 通信和刷新

### Week 2：网络 + 数据获取
- [ ] 移植现有 Wi-Fi 连接逻辑（`wifi_stack_init`、`wifi_event`）
- [ ] 实现 AP 配网模式（复用 `portal_http`）
- [ ] 实现基础 HTTP 客户端（复用 `frame_client` 模式）
- [ ] 预留远端数据接口（GitHub API / Hack Club）

### Week 3：存储 + 配置系统
- [ ] 实现 `badge_config_t` NVS 读写
- [ ] 实现配置版本化和迁移
- [ ] 实现本地资料存储
- [ ] 实现远端数据缓存（TTL + 版本号）

### Week 4：轮换 + 电源管理
- [ ] 实现多模板轮换（默认 5 分钟）
- [ ] 实现电源状态机（Active/Idle/DeepSleep）
- [ ] 实现按键唤醒和翻页
- [ ] 实现低电量保护

### Week 5：Web 后台 + 集成测试
- [ ] 实现本地 Web 管理页（SoftAP + HTTP）
- [ ] 实现配置项：Wi-Fi、轮换间隔、电源策略
- [ ] 端到端测试：配网 → 同步 → 显示 → 轮换 → 睡眠

---

## 6) 风险点与测试清单

### 风险点

| 风险 | 影响 | 缓解措施 |
|------|------|----------|
| 墨水屏残影 | 显示质量下降 | 支持局刷/全刷策略配置 |
| Wi-Fi 重连耗时 | 同步延迟 | 实现多 Wi-Fi 优先级和快速重连 |
| NVS 存储磨损 | 配置丢失 | 减少写入频率，使用 wear leveling |
| 电池电压采样不准 | 低电保护失效 | 多次采样取平均，加入温度补偿 |
| 模板渲染内存不足 | 崩溃 | 使用静态缓冲区，避免动态分配 |
| 远端 API 变更 | 数据解析失败 | 版本化 BadgeData，支持迁移 |

### 测试清单（离线场景优先）

**基础功能：**
- [ ] 首次启动进入 AP 配网模式
- [ ] 配网后自动连接 Wi-Fi
- [ ] 无 Wi-Fi 时显示本地缓存内容
- [ ] 断电后重启保留配置和显示内容

**网络场景：**
- [ ] Wi-Fi 断开后自动重连
- [ ] 多 Wi-Fi 优先级切换
- [ ] 同步失败不影响当前显示
- [ ] 24h 自动更新触发

**电源场景：**
- [ ] 空闲 5 分钟后进入 DeepSleep
- [ ] 按键唤醒正常
- [ ] 低电量时降低刷新频率
- [ ] 低电量时暂停同步

**显示场景：**
- [ ] 5 分钟自动轮换模板
- [ ] 手动按键翻页
- [ ] 局刷/全刷策略生效
- [ ] 长时间显示无残影（需实际测试）

---

## 架构总览

```
┌─────────────────────────────────────────────────────────────┐
│                    Badge Firmware Architecture               │
├─────────────┬─────────────┬────────────┬──────────┬──────────┤
│    net/     │  storage/   │   render/  │  power/  │ webadmin/│
│             │             │            │          │          │
│ - Wi-Fi STA│ - NVS Config│ - Template │ - State  │ - SoftAP │
│ - AP Mode  │ - BadgeData │ - Renderer │ - Sleep  │ - HTTP   │
│ - HTTP     │ - Image     │ - Buffer   │ - Wake   │ - Auth   │
│ - NTP      │ - Cache     │ - Refresh  │ - Battery│ - CSRF   │
└─────────────┴─────────────┴────────────┴──────────┴──────────┘
         │           │           │           │          │
         └───────────┴───────────┴───────────┴──────────┘
                             │
                      ┌──────▼──────┐
                      │  scheduler/ │
                      │             │
                      │ - 24h Sync  │
                      │ - 5min Rot  │
                      │ - DeepSleep │
                      └─────────────┘
```

### 模块职责

| 模块 | 职责 | 复用现有代码 |
|------|------|--------------|
| `net/` | Wi-Fi 管理、HTTP 拉取、NTP 校时 | `wifi_stack_init`、`frame_client` |
| `storage/` | NVS 配置、BadgeData 缓存、图片存储 | `config_store`、`image_store` |
| `render/` | 模板引擎、帧缓冲、刷新策略 | `status_screen`、`uc8251d_minimal` |
| `power/` | 电源状态机、电池管理、睡眠唤醒 | 新增 |
| `webadmin/` | SoftAP、HTTP 配置页、鉴权 | `portal_http` |
| `scheduler/` | 定时任务、轮换调度、更新检查 | 新增 |

---

## 关键设计决策

1. **复用现有驱动**：`uc8251d_minimal`、`config_store`、`frame_client`、`portal_http` 可直接复用或最小改动移植
2. **数据模型扩展**：在 `desk_config_t` 基础上扩展 `badge_config_t`，保持向后兼容
3. **模板系统抽象**：定义 `template_renderer_t` 接口，支持后续扩展 SVG/脚本渲染
4. **离线优先**：所有展示内容必须有本地缓存，网络仅用于更新
5. **渐进式增强**：MVP 只实现单模板 + 基础轮换，后续再扩展多模板和动画

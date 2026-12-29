# 电机故障与决策案例

链接指向公开开发记录或本站检查清单。公开提交中的现象和数值仅属于当时的样本。通用题没有独立实测结论。检索排名只用于选择下一项复核。

## FOC-001 转速只有一半，控制中断频率减半

- 适用范围　Gimal F103 有感
- 检索词　ISR超时 速度上不去 转速上不去 20kHz 10kHz 低速摆动 435rpm 算力 定点化
- 历史证据　博客照片显示 GPIO 10.01 kHz、正脉宽 82.51 μs。后续提交称 42 μs，缺同条件复测波形。
- 复核方法　预算 50 μs 仅对应当时 20 kHz。核对 GPIO 包围范围、ADC 触发和回调计数。若触发本就减半，先查分频与更新源。
- 来源　[调试博客 207-234](https://github.com/52debugder/MyBlog/blob/bd60d5f9006fe13b3027c4d6c5d9d49e7fa355c9/src/content/posts/foc-debug-2026-06-22.md#L207-L234) · [FOC 7b703e7](https://github.com/52debugder/FOC/commit/7b703e7520fd5d6ab651d0c60f5974502666d064) · [FOC 5aa04c2](https://github.com/52debugder/FOC/commit/5aa04c2a3c46935068be75f271cfb216ae1b493e)

## FOC-002 Iq 跟随带偏差，Id 串扰

- 适用范围　2804 AS5600
- 检索词　电角度偏移 零位 电流环震荡 q轴跟不上
- 历史证据　笔记记载改角度后跟踪改善，仍有震荡待查。
- 复核方法　同组原始三相离线重算正反向 dq，分离固定偏移、随速度变化的时延与电流偏置。禁止复用历史角度。
- 来源　[调试博客 105-140](https://github.com/52debugder/MyBlog/blob/bd60d5f9006fe13b3027c4d6c5d9d49e7fa355c9/src/content/posts/foc-debug-2026-06-22.md#L105-L140)

## FOC-003 开环平稳，一闭环就抖动或失速

- 适用范围　2804 有感
- 检索词　开闭环 电流相序 极性 采样映射 闭环乱转
- 历史证据　笔记对比显示两条路径的采样相名与符号不一致。
- 复核方法　用同一 ADC 三元组分别通过开、闭环前处理，逐项比对零偏、有效相、缺相重构和保护输入。两条路径一致后再查角度。
- 来源　[调试博客 44-103](https://github.com/52debugder/MyBlog/blob/bd60d5f9006fe13b3027c4d6c5d9d49e7fa355c9/src/content/posts/foc-debug-2026-06-22.md#L44-L103)

## FOC-004 调制比例不一致，最高转速受限

- 适用范围　H723 无感 ROV
- 检索词　转速上不去 速度上不去 根号3 SVPWM 饱和 占空比
- 历史证据　两处历史提交改过调制换算，ROV 同时改了电压限幅。
- 复核方法　给定同一物理电压矢量，从 CCR 反算线电压并检查六扇区边界、零矢量和过调制。先确认 Clarke 归一化，不能直接补 √3。
- 来源　[FOC ab94f3c](https://github.com/52debugder/FOC/commit/ab94f3cb057398ccafb7bbb2a2bb1f4fd2ab3189) · [STM32H723ZGT6_ROV 9e37111](https://github.com/yul78/STM32H723ZGT6_ROV/commit/9e3711188a3eba0ca3686f0cd8e9a54cd32411b4)

## FOC-005 电流环限幅 12 的单位误读

- 适用范围　ROV 无感
- 检索词　限流 12A 转速上不去 电压打满 PI_LIMIT 电流上限
- 历史证据　博客中的 12 对应历史 PI 输出电压限制，后续换回母线相关表达式。
- 复核方法　沿 target、error、integral、output 和 SVPWM 分别标注 A、V、标幺。核实独立相电流保护，禁止据此提高限流。
- 来源　[调试博客 307-319](https://github.com/52debugder/MyBlog/blob/bd60d5f9006fe13b3027c4d6c5d9d49e7fa355c9/src/content/posts/foc-debug-2026-06-22.md#L307-L319) · [STM32H723ZGT6_ROV 0610f1e](https://github.com/yul78/STM32H723ZGT6_ROV/commit/0610f1efef3b069022c9447293297a952faf8613) · [STM32H723ZGT6_ROV 9e37111](https://github.com/yul78/STM32H723ZGT6_ROV/commit/9e3711188a3eba0ca3686f0cd8e9a54cd32411b4)

## FOC-006 开环切闭环瞬间停转再恢复

- 适用范围　ROV 无感
- 检索词　切闭环掉速 切换顿挫 启动 速度积分 无扰切换
- 历史证据　笔记和提交涉及切换时积分初值，后续又修改。
- 复核方法　对齐切换前后的有效角、速度估计、Iq 给定及电压饱和。若电流连续而角度突变，转向观测器交接。不要复制固定积分初值。
- 来源　[调试博客 307-313](https://github.com/52debugder/MyBlog/blob/bd60d5f9006fe13b3027c4d6c5d9d49e7fa355c9/src/content/posts/foc-debug-2026-06-22.md#L307-L313) · [STM32H723ZGT6_ROV 0610f1e](https://github.com/yul78/STM32H723ZGT6_ROV/commit/0610f1efef3b069022c9447293297a952faf8613) · [STM32H723ZGT6_ROV 9e37111](https://github.com/yul78/STM32H723ZGT6_ROV/commit/9e3711188a3eba0ca3686f0cd8e9a54cd32411b4)

## FOC-007 高速正 Id 异常，根因 OPEN

- 适用范围　关节伺服
- 检索词　高速Id Id异常 Id变大 高速抖动 正Id 硬件保护 过流 PWM时序 Break
- 证据边界　通用排查题，待用当前项目取证。
- 复核方法　对齐 ADC、角度、PI、PWM Pending/Active、相电流与首故障，区分遥测错拍、实际电流和延迟。不能用负 Id 抵消。
- 方法　[检查清单](control.md)

## ENC-001 速度反馈与目标方向相反

- 适用范围　Gimal 2804
- 检索词　负数 反转 方向错 编码器符号
- 历史证据　博客首个工况正目标负反馈，另一段正反馈不足不支持同一解释。
- 复核方法　对照原始机械角跨圈增量、约定正方向、目标与反馈的轴侧。不要同时改相序和角度符号。
- 来源　[调试博客 142-192](https://github.com/52debugder/MyBlog/blob/bd60d5f9006fe13b3027c4d6c5d9d49e7fa355c9/src/content/posts/foc-debug-2026-06-22.md#L142-L192)

## ENC-002 角度在变但速度接近零

- 适用范围　Gimal AS5600
- 检索词　测速为零 速度为0 时间单位 dt 微秒
- 历史证据　记录指向速度差分时间单位，Gimal 后续代码把微秒换成秒。
- 复核方法　用已知角增量和时间戳离线重放，含微秒计数回绕、重复样本和漏样。若原始角冻结，先判通信。
- 来源　[调试博客 194-205](https://github.com/52debugder/MyBlog/blob/bd60d5f9006fe13b3027c4d6c5d9d49e7fa355c9/src/content/posts/foc-debug-2026-06-22.md#L194-L205) · [FOC ddadf5f](https://github.com/52debugder/FOC/commit/ddadf5fc2607d82706f081981e5f2941c2a476cf)

## ENC-003 低速摆动与速度估计窗口

- 适用范围　Gimal F103
- 检索词　低速抖动 云台 AS5600 量化 累计窗口
- 历史证据　分支末提交调整低速速度处理，仍报告更高转速抖动。
- 复核方法　相同轨迹比较固定差分与累计窗口的量化和群延迟。保留样本序号，捕捉切换门限两侧的突变。
- 来源　[FOC ddadf5f](https://github.com/52debugder/FOC/commit/ddadf5fc2607d82706f081981e5f2941c2a476cf)

## ENC-004 校准无效却能进入闭环

- 适用范围　关节伺服
- 检索词　标定无效 校准失败 准入 断电保存
- 证据边界　通用排查题，待用当前项目取证。
- 复核方法　离线覆盖空白、损坏、错设备、过期校准和未置零。串口与总线都应拒绝越权，保留 STOP。
- 方法　[检查清单](gates.md)

## SMO-001 水下升速后 PLL 失锁

- 适用范围　ROV
- 检索词　推进器 水下失锁 2500rpm 滑模 角度误差
- 历史证据　提交引入失锁保护并继续修改水下高速失锁行为，实测边界待核。
- 复核方法　对齐反电动势幅值、PLL 残差、指令方向、电压余量及负载。若先饱和后失锁，不先归因 PLL 增益。
- 来源　[STM32H723ZGT6_ROV e05a94b](https://github.com/yul78/STM32H723ZGT6_ROV/commit/e05a94b02ebd197258ad2ef6abe44007d29044bb) · [STM32H723ZGT6_ROV ba5635f](https://github.com/yul78/STM32H723ZGT6_ROV/commit/ba5635fd6e7b9d4120fe3f465129683dd357970e)

## SMO-002 纯无感低速振荡，定角失败

- 适用范围　FOC main 2804
- 检索词　低速失锁 低速抖动 定位置 HFI 高频注入
- 历史证据　提交记录定角未成功，主分支配置中 HFI_ENABLE 被注释。
- 复核方法　检查编译开关、可观测区和角度有效判据，区分框架、实际启用和验收。对零速保持不承诺能力。
- 来源　[FOC 4dbda3d](https://github.com/52debugder/FOC/commit/4dbda3d9daf54144b34c5df18ecba324b445a6e5) · [FOC ab94f3c](https://github.com/52debugder/FOC/commit/ab94f3cb057398ccafb7bbb2a2bb1f4fd2ab3189) · [FOC bd069f6](https://github.com/52debugder/FOC/commit/bd069f682d55d580ea8cd450ade40453006c56fd)

## SMO-003 弱磁后发热、降速或卡死

- 适用范围　FOC main 与 ROV
- 检索词　负Id 弱磁发热 高速掉速 卡死
- 历史证据　两个项目的提交报告了不同副作用，没有统一成功结论。
- 复核方法　保留禁用基线，回看电压余量、电流矢量、温度和失锁顺序。仅作为 G7 评审输入，不用于处理 未经定位的正 Id 异常。
- 来源　[FOC 81038a1](https://github.com/52debugder/FOC/commit/81038a16b00056ac872bda9531cd2944e54cdd60) · [STM32H723ZGT6_ROV 37ae66d](https://github.com/yul78/STM32H723ZGT6_ROV/commit/37ae66d1fb243fa8436c645ae6ea8dae36f40f03)

## ADC-001 ADC 中断进不去

- 适用范围　ESC LKS32MC071
- 检索词　没有中断 ADC不进中断 不触发 ADC0
- 历史证据　出现两次相关修复记录。
- 复核方法　区分触发事件、序列完成标志、使能位、向量、清标志和进入控制的条件。只观察控制分支 GPIO 会漏计提前返回。
- 来源　[HighPower-ESC 1ee9cac](https://github.com/52debugder/HighPower-ESC/commit/1ee9caca5aab4b30295e8ebc6bb3967d830863e6) · [HighPower-ESC 85b6318](https://github.com/52debugder/HighPower-ESC/commit/85b6318db8131e8a38beeb36ee3103c0196eb59d)

## ADC-002 ADC 与 PWM 频率不一致

- 适用范围　ESC LKS32MC071
- 检索词　中断频率减半 ADC触发 MCPWM T0 T1 PWM频率对不上
- 历史证据　历史差异同时改 TCNT、触发源、更新中断选择和 GPIO 标记位置。
- 复核方法　从硬件触发到完整控制分别计数，确认中心对齐的事件数。多项同时修改不能证明某一位是唯一原因。
- 来源　[HighPower-ESC ab758c6](https://github.com/52debugder/HighPower-ESC/commit/ab758c61af1efe19299b73cf178e65b7573266bb)

## ADC-003 ADC 注入组无法触发

- 适用范围　STM32
- 检索词　ADC没有中断 Injected JEOC JEOS CC4
- 证据边界　通用排查题，待用当前项目取证。
- 复核方法　对照预期触发、实际初始化、启动顺序、边沿、注入序列与回调过滤。逐段定位首个缺失事件。
- 方法　[检查清单](control.md)

## ADC-004 ADC 规则组采样值不变

- 适用范围　STM32
- 检索词　规则组 ADC冻结 DMA不更新 采样卡住 卡死
- 证据边界　通用排查题，待用当前项目取证。
- 复核方法　核实转换完成、DMA 计数、目标地址、索引与发布快照，区分原始码不变和缓存陈旧。
- 方法　[检查清单](control.md)

## PWM-001 PWM 实际频率错误

- 适用范围　ESC LKS
- 检索词　频率不对 波形频率 分频 计数器
- 历史证据　移植期多次修正 PWM 参数。
- 复核方法　重建实际时钟源、分频、单程或往返计数和周期寄存器定义，分别测载波及更新事件，禁止搬用 STM32 公式。
- 来源　[HighPower-ESC ce12453](https://github.com/52debugder/HighPower-ESC/commit/ce12453146c4d14a3cb5026d9963dca35adb499a) · [HighPower-ESC f4c9c67](https://github.com/52debugder/HighPower-ESC/commit/f4c9c6719ae3cc4968449214feae8a35d46c6fbb)

## HW-001 输出 PWM 后预驱动发热

- 适用范围　ESC
- 检索词　驱动芯片发烫 栅极发热 预驱发热
- 历史证据　有多次软件修改记录且后续更换预驱动，热条件待核。
- 复核方法　停止带功率复现。核对装配、极性、默认态、使能、栅极网络和死区，区分驱动静态异常与开关相关损耗。
- 来源　[HighPower-ESC dcb5edf](https://github.com/52debugder/HighPower-ESC/commit/dcb5edfa2536cf6a5ba732f908f895b1a1be4586) · [HighPower-ESC 85b6318](https://github.com/52debugder/HighPower-ESC/commit/85b6318db8131e8a38beeb36ee3103c0196eb59d) · [HighPower-ESC 9cb7cff](https://github.com/52debugder/HighPower-ESC/commit/9cb7cff0d934a3c8234084fc24314e863fa07687)

## HW-002 MOS 管异常发热

- 适用范围　ESC
- 检索词　MOS发烫 功率管发热 逆变桥发热
- 历史证据　优化提交同时改动 PWM、驱动及其他文件，缺完整热曲线。
- 复核方法　先检查桥臂互锁、故障关断及配置。热结论需绑定器件、环境、接线、负载、持续时间和测点。
- 来源　[HighPower-ESC 297fbb3](https://github.com/52debugder/HighPower-ESC/commit/297fbb3d3658e1b2ec5f3cd99c4b8859755fd002)

## HW-003 移植后 SPI 通信异常

- 适用范围　ESC
- 检索词　SPI读不到 预驱寄存器 通讯不通
- 历史证据　提交记录通过干净外设例程重新移植。
- 复核方法　比较片选、时钟、帧宽、复用、读响应顺序和电平。最小参考工程只用于定位差异，保留已有保护。
- 来源　[HighPower-ESC 222bc3f](https://github.com/52debugder/HighPower-ESC/commit/222bc3f704b8fc1b0720ef5927f8b3094e33a15e)

## SYS-001 双电机控制参数互相影响

- 适用范围　ROV
- 检索词　双轴串扰 多电机耦合 全局变量 RTOS
- 历史证据　差异显示 dq 临时值和缩放状态曾跨实例共享。
- 复核方法　用 A 单独执行与 A/B 交错相同输入对照，逐拍比较各自的积分、缩放和输出。检查回调索引及静态局部量。
- 来源　[STM32H723ZGT6_ROV 9bb97db](https://github.com/yul78/STM32H723ZGT6_ROV/commit/9bb97db99cfeeb15adc3b12a8ebca859bdb2e4fe)

## SYS-002 一台电机重启导致另一台也重启

- 适用范围　ROV
- 检索词　双电机重启 推进器 联动复位 多轴 观测器互扰
- 历史证据　修复把角度误差和滑模饱和比例迁入实例。
- 复核方法　离线只重置 A，验证 B 私有状态与不复位的对照一致。共享母线、急停等联锁须按设计传播。
- 来源　[STM32H723ZGT6_ROV e4ef315](https://github.com/yul78/STM32H723ZGT6_ROV/commit/e4ef31596707d3a3ade0e438f09f9ad37853fd2a)

## SYS-003 供电顺序改变后触发保护

- 适用范围　电源状态机
- 检索词　上电顺序 误保护 母线欠压 上电误触
- 证据边界　通用排查题，待用当前项目取证。
- 复核方法　离线重放逻辑先到、母线先到、跌落和恢复，区分未就绪与运行故障，禁止重放旧指令。
- 方法　[检查清单](gates.md)

## COMM-001 VOFA 串口乱码

- 适用范围　ESC
- 检索词　VOFA+ 乱码 JustFloat 帧尾 串口丢包
- 历史证据　新增发送功能后有修复提交。
- 复核方法　先取原始字节，核对波特率、大小端、通道数、尾标记、缓冲重用和带宽，禁止按分隔符盲切载荷。
- 来源　[HighPower-ESC 1e762c2](https://github.com/52debugder/HighPower-ESC/commit/1e762c2d12943e0b1c8dfcda09ca724e8987e999) · [HighPower-ESC 125f8d6](https://github.com/52debugder/HighPower-ESC/commit/125f8d6dcdc5b579e65d010a9b8b7a74c8123e79)

## SPD-001 起步延迟，Iq 建立后仍不动

- 适用范围　速度环
- 检索词　起动延迟 起步慢 追速慢 启动慢 静摩擦 ChargeDelay
- 证据边界　通用排查题，待用当前项目取证。
- 复核方法　分开命令接收、状态准入、斜坡、Iq 跟踪、首次角变和稳速，检查负载与测速窗口。
- 方法　[检查清单](control.md)

## SPD-002 反转过零停顿，积分看似变慢

- 适用范围　速度环
- 检索词　过零停留 换向停顿 反转卡顿 速度积分 Ki
- 证据边界　通用排查题，待用当前项目取证。
- 复核方法　同轴侧对齐 P、I、误差、输出和 Iq，按独立更新比较积分增量，排除饱和和保持帧。
- 方法　[检查清单](control.md)

## SPD-003 低速周期波动接近机械一阶

- 适用范围　编码器与测速
- 检索词　低速抖动 转速波动 速度纹波 PLL丢样 周期性
- 证据边界　通用排查题，待用当前项目取证。
- 复核方法　按真实时间及机械角分别分箱，核对漏样间隔和独立角度。频谱接近不能区分机械负载与测速误差。
- 方法　[检查清单](control.md)

## SPD-004 调速度 Kp 后波动消失

- 适用范围　速度环 A/B
- 检索词　转速冻结 调参 A/B 零标准差
- 证据边界　通用排查题，待用当前项目取证。
- 复核方法　先排除故障和反馈冻结。只在同工况比较偏差、纹波和饱和时长。
- 方法　[检查清单](control.md)

## SPD-005 修改转矩常数 Kt 后零速抖动

- 适用范围　速度 PI 输出模型转矩，按 Iq = 转矩 / Kt 换算电流给定
- 检索词　转矩常数 力矩常数 Kt 速度环 PI 增益 零速抖动 积分 电流给定
- 证据边界　通用排查题。增益变化可由公式推算，抖动根因仍待验证。
- 复核方法　在轴侧、单位、误差序列、PI 参数及周期不变且未限幅时，比例电流分量和每拍积分电流增量都按旧 Kt / 新 Kt 缩放。先核对固件选型、编码器方向和电角度标定，再对齐速度误差、比例项、积分项、Iq 给定与反馈及限幅标志。若 PI 直接输出电流，则上述换算不适用。
- 方法　[检查清单](control.md)

## POS-001 最终超调小，运动中却跟不上轨迹

- 适用范围　位置伺服
- 检索词　跟随误差 位置环滞后 到位 位置误差 动态跟踪
- 证据边界　通用排查题，待用当前项目取证。
- 复核方法　比较目标、规划参考和反馈，分开运动和保持窗口，检查速度限制与 Iq 余量。
- 方法　[检查清单](control.md)

## POS-002 重入位置模式先回转

- 适用范围　位置伺服
- 检索词　模式切换 跳变 回零 重新进入位置
- 证据边界　通用排查题，待用当前项目取证。
- 复核方法　离线重放非零位置退出后再进入，核对反馈锁存、参考初始化、积分和上一条目标是否失效。
- 方法　[检查清单](control.md)

## DATA-001 边界帧显示异常电流或母线

- 适用范围　串口数据
- 检索词　假过流 坏帧 串口 错帧
- 证据边界　通用排查题，待用当前项目取证。
- 复核方法　保留原始字节与首故障，检查对齐、端序、定长帧尾和字段一致性。独立核查保护链。
- 方法　[检查清单](experiments.md)

## DATA-002 停机后 dq 不变，ADC 仍更新

- 适用范围　遥测
- 检索词　空闲 旧反馈 冻结 锁存 Break故障后
- 证据边界　通用排查题，待用当前项目取证。
- 复核方法　追踪各字段更新时间和保护分支，不用陈旧转速推断滑行或保持。
- 方法　[检查清单](experiments.md)

## HW-004 README 与预驱动、分流配置冲突

- 适用范围　ESC revA
- 检索词　DRV8353 DRV8323 三电阻 双电阻 2shunt 3shunt 板卡身份
- 历史证据　125f8d6 文档仍写 8353S 与双采样，入口引用 8323，宏选择三采样。实装待核。
- 复核方法　按板号和 BOM、实物、驱动调用、有效宏及二进制依次求证。冲突未消除前只允许离线分析。
- 来源　[HighPower-ESC 125f8d6](https://github.com/52debugder/HighPower-ESC/commit/125f8d6dcdc5b579e65d010a9b8b7a74c8123e79) · [HighPower-ESC 9cb7cff](https://github.com/52debugder/HighPower-ESC/commit/9cb7cff0d934a3c8234084fc24314e863fa07687)

## SYS-004 模式切换被拒后参数丢失

- 适用范围　MIT 控制
- 检索词　MIT切换失败 丢参数 命令仲裁
- 证据边界　通用排查题，待用当前项目取证。
- 复核方法　对比非法请求前后控制快照。拒绝命令不改有效参数，也不应刷新命令有效期。
- 方法　[检查清单](control.md)

## SYS-005 V/F 停机后保留旧速度

- 适用范围　开环状态机
- 检索词　VF重启 残余命令 自动启动
- 证据边界　通用排查题，待用当前项目取证。
- 复核方法　检查斜坡、缓存、目标与命令代次，恢复通信或复位不得重放旧动作。
- 方法　[检查清单](control.md)

## COURSE-001 母工程可校准而单课不行

- 适用范围　教学例程
- 检索词　母工程 例程校准失败 课程同步 生成 丢失Flash
- 证据边界　通用排查题，待用当前项目取证。
- 复核方法　核对裁剪规则、启动顺序、状态机和持久化权限。保护手写内容，禁止为复现而开启写入。
- 方法　[检查清单](control.md)

## COMM-002 独立 CAN 成功但目标节点收不到帧

- 适用范围　CAN 控制
- 检索词　CAN不通 滤波器 位速率 总线 失联 收不到帧
- 证据边界　通用排查题，待用当前项目取证。
- 复核方法　核实实际内核时钟、位时序、滤波槽、ID、收发器待机与终端。收帧、命令仲裁与超时分别取证。
- 方法　[检查清单](control.md)

## FOC-008 饱和解除后积分拖尾

- 适用范围　ROV
- 检索词　抗饱和 反算 积分饱和 慢恢复
- 历史证据　提交引入反算抗饱和。实际改善程度待原始 A/B。
- 复核方法　离线重放正负阶跃，记录限幅前后电压、反算差和积分恢复。核对整体矢量限幅、前馈和积分量纲。
- 来源　[STM32H723ZGT6_ROV db20078](https://github.com/yul78/STM32H723ZGT6_ROV/commit/db200785ec4f3c87ae336f617ac3efbaafddf6d6)

## FOC-009 电流正峰很大，平均值却接近零

- 适用范围　关节伺服
- 检索词　电流正峰 峰值很大 Id波动 平均值 纹波
- 证据边界　通用排查题，待用当前项目取证。
- 复核方法　区分峰值、均值和标准差。按方向、速度、角度与加减速分段，并核实独立相电流。
- 方法　[检查清单](control.md)

## VF-001 V/F 图注和发送端通道数不一致

- 适用范围　开环
- 检索词　VF V/F 开环跟踪 电压给定 斜坡死区 电角速度 诊断图
- 证据边界　通用排查题，待用当前项目取证。
- 复核方法　先找采集版本发送函数及镜像，用首帧归零的角差只能看趋势。未知列保持未命名。
- 方法　[检查清单](experiments.md)

## DATA-003 同一串口记录解码帧数相差一帧

- 适用范围　VOFA JustFloat
- 检索词　伪帧尾 少一帧 解帧 帧数不一致 负零 浮点 串口丢帧
- 证据边界　通用排查题，待用当前项目取证。
- 复核方法　检查跨字段尾标记，比较相邻标记间距、同余偏移和连续定长帧，保留可疑字节位置。
- 方法　[检查清单](experiments.md)


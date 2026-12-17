# NEC Handset

针对 Home Assistant Core 2026.12 的本地自定义集成。通过 HA 的 InfraredReceiverConsumerEntity 订阅接收器，使用 HA 自带的 infrared-protocols 解析信号。每个接收器可以配置一次，生成一个独立的遥控器设备和一个事件实体。

1. 在 HA 的「设置 → 设备与服务 → 实体」查找 infrared 域中设备类别为 receiver 的实体。已有接收实体就跳过固件配置。如果只有发射器或旧 binary_sensor，可参考 proxy-example.yaml，把代理绑定到现有 remote_receiver。保留原来的引脚和反相设置。
2. 在 HACS 右上角菜单打开「自定义存储库」，添加 `https://github.com/MountComb/ha-nec-handset`，类别选择 Integration。搜索 NEC Handset，下载后重启 HA。也可以手动复制 `custom_components/nec_handset` 到 HA 配置目录下的 `custom_components/` 并重启。
3. 打开「设置 → 设备与服务 → 添加集成」，搜索 NEC Handset，选择房间对应的接收器。多个房间分别添加。接收器实体 ID 如有变更，需重新添加并核对自动化引用。
4. 在开发者工具的「状态」中找到新 event 实体。连按两次 A，时间戳应连续变化，两次 event_type 都是 a。再按 OK，event_type 应变成 ok。
5. 在 HA 自动化中监听遥控器事件实体的状态变化，并读取新状态的 `event_type` 属性。数字组合使用 `event_type: number`，完整数字保存在 `digits` 字符串属性中。监听状态变化可以捕获连续按下同一按键。
6. 验证后删除 ESPHome 中对应的按键 binary_sensor 并重新刷写。旧的不可用实体可以在确认无引用后清理。

仅识别地址 0xFF00 和 decoder.py 中的按键表。独立的 NEC 短重复帧不触发事件，长按时若遥控器连续发送完整帧则每帧都可能触发。两个接收器同时收到同一信号时各自触发，无法区分发出相同编码的遥控器。

test_decoder.py 使用原配置的 16 位码生成模拟波形。已在 infrared-protocols 10.8.0 上验证。未做 HA 实例或实机测试。

## 1.1.0 数字键

通过 HACS 更新后重启 HA。旧的单数字 event_type 已统一为 number，输入内容见 digits 字符串（保留前导零）。每个接收器独立缓存。按满 3 位立即提交，否则末位之后等待 1.2 秒或按 OK 提交。提交后再按 OK 会发出普通 ok。其他功能键取消未提交的数字并正常触发。接收器离线或集成卸载时清空缓存。修改 keypad.py 中 MAX_DIGITS 或 IDLE_SECONDS 后重启 HA 可调整默认值。

运行 `python3 test_keypad.py` 可独立测试数字组合逻辑。

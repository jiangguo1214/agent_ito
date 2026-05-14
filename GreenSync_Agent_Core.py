import json
import logging
from datetime import datetime
from typing import List, Dict, Any, Optional

# 配置日志，用于展示 Agent 的推理过程
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("GreenSync-System")

# =================================================================
# 1. 基础 Agent 抽象类
# =================================================================
class BaseAgent:
    def __init__(self, name: str):
        self.name = name
        self.logger = logging.getLogger(name)

    def think(self, prompt: str):
        self.logger.info(f"Thinking: {prompt}")

# =================================================================
# 2. 感知决策 Agent (Perception Agent)
# =================================================================
class SensorIntelligenceAgent(BaseAgent):
    """
    负责解析复杂的 IoT 传感器数据，并利用 LLM 逻辑判断环境趋势。
    """
    def analyze_environment(self, sensor_payload: Dict[str, Any]) -> Dict[str, Any]:
        self.think("正在综合分析室内外温差、光照强度及人体感应数据...")
        
        temp = sensor_payload.get("indoor_temp", 25)
        is_sunny = sensor_payload.get("is_sunny", True)
        occupancy = sensor_payload.get("occupancy", False)
        
        # 模拟长链推理分支
        status = "NORMAL"
        confidence = 0.95
        
        if temp > 26 and is_sunny:
            status = "THERMAL_LOAD_HIGH"
            reason = "室内热负荷过高：强阳光直射且温升速率超过 0.5°C/h。"
        elif not occupancy:
            status = "EMPTY_HOUSE"
            reason = "检测到室内无人，进入能效优先模式。"
        else:
            reason = "环境参数处于舒适区间。"

        return {
            "status": status,
            "reasoning": reason,
            "confidence": confidence,
            "timestamp": datetime.now().isoformat()
        }

# =================================================================
# 3. 策略调度 Agent (Energy Strategy Agent)
# =================================================================
class EnergyStrategyAgent(BaseAgent):
    """
    结合实时电价（峰谷电）与用户习惯，生成最优能效调度方案。
    """
    def compute_optimal_strategy(self, env_data: Dict[str, Any], grid_info: Dict[str, Any]) -> Dict[str, Any]:
        self.think("正在检索实时电价网关并计算成本最优解...")
        
        current_price = grid_info.get("current_price", 0.6)
        next_hour_price = grid_info.get("next_hour_price", 1.2)
        env_status = env_data.get("status")

        # 核心逻辑推理：电价博弈
        decision = "HOLD"
        logic_chain = []

        if env_status == "THERMAL_LOAD_HIGH":
            if next_hour_price > current_price:
                decision = "PRE_COOL"
                logic_chain = [
                    "识别到即将进入高峰电价期",
                    "当前室内热负荷持续增长",
                    "决策：在低价期提前启动制冷设备，利用墙体热容进行蓄冷"
                ]
            else:
                decision = "ACTIVE_COOL"
                logic_chain = ["当前电价平稳，按需开启制冷"]
        
        elif env_status == "EMPTY_HOUSE":
            decision = "ENERGY_SAVING"
            logic_chain = ["检测到无人居住，切断非核心电器电源，调高空调休眠温度"]

        return {
            "strategy_code": decision,
            "logic_chain": logic_chain,
            "expected_saving": "15%-30%"
        }

# =================================================================
# 4. 执行编排 Agent (IoT Orchestrator Agent)
# =================================================================
class IoTOrchestratorAgent(BaseAgent):
    """
    将高维策略转化为具体的 Xiaomi IoT 设备控制序列。
    """
    def dispatch_commands(self, strategy: Dict[str, Any]) -> List[Dict[str, Any]]:
        self.think(f"正在将策略 [{strategy['strategy_code']}] 编排为设备指令流...")
        
        commands = []
        code = strategy["strategy_code"]

        if code == "PRE_COOL":
            commands = [
                {"id": "curtain_001", "service": "set_position", "value": 0, "desc": "关闭米家智能窗帘以减少辐射热"},
                {"id": "ac_living_room", "service": "set_temperature", "value": 22, "desc": "空调开启强力预冷模式"},
                {"id": "humidifier_01", "service": "set_mode", "value": "auto", "desc": "优化室内体感湿度"}
            ]
        elif code == "ENERGY_SAVING":
            commands = [
                {"id": "ac_living_room", "service": "set_operation_mode", "value": "eco", "desc": "空调切换至节能模式"},
                {"id": "plug_water_heater", "service": "turn_off", "value": None, "desc": "关闭热水器电源以规避待机功耗"}
            ]

        for cmd in commands:
            print(f"  [EXECUTE] -> 设备: {cmd['id']} | 操作: {cmd['service']} | 目标: {cmd['value']}")
        
        return commands

# =================================================================
# 5. 主工作流驱动 (Workflow Controller)
# =================================================================
def run_green_sync_demonstration():
    print("\n" + "="*50)
    print("   Green-Sync AIoT Autonomous System Initializing")
    print("="*50 + "\n")

    # 模拟环境输入 (Input)
    mock_iot_data = {
        "indoor_temp": 28.5,
        "is_sunny": True,
        "occupancy": True
    }
    mock_grid_data = {
        "current_price": 0.48,      # 谷电
        "next_hour_price": 1.52     # 峰电预警
    }

    # 初始化多 Agent 协同系统
    percept_agent = SensorIntelligenceAgent("Perception-Agent")
    strategy_agent = EnergyStrategyAgent("Strategy-Agent")
    iot_agent = IoTOrchestratorAgent("Orchestrator-Agent")

    # 执行长链推理流程
    # Step 1: 感知
    env_analysis = percept_agent.analyze_environment(mock_iot_data)
    logger.info(f"环境推断结果: {env_analysis['reasoning']}")

    # Step 2: 决策
    optimal_plan = strategy_agent.compute_optimal_strategy(env_analysis, mock_grid_data)
    logger.info(f"生成最优策略: {optimal_plan['strategy_code']}")
    for step in optimal_plan['logic_chain']:
        print(f"    - 推理逻辑: {step}")

    # Step 3: 编排与执行
    final_execution_flow = iot_agent.dispatch_commands(optimal_plan)

    print("\n" + "="*50)
    print(f"   Workflow Completed. Commands Dispatched: {len(final_execution_flow)}")
    print("="*50 + "\n")

if __name__ == "__main__":
    try:
        run_green_sync_workflow = run_green_sync_demonstration()
    except Exception as e:
        logger.error(f"System Error: {e}")
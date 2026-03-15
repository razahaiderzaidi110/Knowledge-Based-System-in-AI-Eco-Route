# EcoRoute Dashboard: Energy Management Simulator

EcoRoute is an intelligent Smart Grid Energy Manager modeled as a **Symbolic Artificial Intelligence Expert System**. It evaluates simulated hardware telemetry covering electrical loads, grid spot pricing, battery storage, solar production, time, and external weather to autonomously determine the single most optimal energy routing decision in real-time.

---

## System Architecture

The project is structured into three primary sub-systems, representing the classic components of an Expert System:

1. **The Fuzzifier (`engine/fuzzifier.py`)**  
   Raw sensor inputs (e.g., `4500 Watts`, `35¢/kWh`, `85% charge`) are precise but difficult to write broad logic around. The Fuzzifier's job is to take these **crisp** inputs and map them into **qualitative linguistic states** (e.g., `HIGH` solar, `CRITICAL` grid price, `NORMAL` battery). It transforms abstract numbers into readable context.

2. **The Knowledge Base (`knowledge_base/`)**  
   - `facts.py`: Serves as the system's "memory" or constants. It holds 34 specific facts: 7 numerical thresholds (like what percentage constitutes a "critical" battery), 19 qualitative state strings (the outputs of the fuzzifier like `STATE_WEATHER_SEVERE`), and 8 action strings.
   - `registry.py`: Holds exactly **25 distinct Rules**. Each rule defines a specific `condition` relying on a combination of fuzzy states and facts, and an `action` representing the routing decision if the condition is met.

3. **The Inference Engine (`engine/inference.py`)**  
   The "brain" of the AI. It uses a **Forward-Chaining** evaluation strategy with strictly restrictive conflict resolution. 
   - All rules are assigned a priority (100 for Safety, 50 for Financial, 10 for Weather, 0 for Default).
   - The engine iterates through the rules from highest priority to lowest.
   - The *first* rule whose condition evaluates to `True` fires its action, and the inference engine halts immediately without evaluating lower-priority rules.

---

## How It Works

When you click **"Synthesize Energy Route"** in the UI, the following pipeline executes:

1. **Data Capture (`core/models.py`)**: The `SensorData` dataclass neatly packages the exact values currently selected on the Streamlit sliders and dropdowns.
2. **Fuzzification Phase**: 
   - `fuzzifier.py` is called. It checks the `SensorData` against the thresholds in `facts.py`.
   - *Example*: A grid price of `35.0` is checked. Since 35 is >= `PEAK_PRICE_THRESHOLD` (30), it is mapped to the fact `"HIGH"` (`STATE_PRICE_HIGH`).
   - The Fuzzifier returns a `FuzzyState` dataclass containing the evaluated states for Time, Price, Solar, Load, Battery, and Weather.
3. **Inference Loop**:
   - The `InferenceEngine` sorts all 25 rules. It starts with Priority 100 Safety rules.
   - For every rule, it executes the `lambda` condition, passing in the current `FuzzyState` and the `FACTS` dictionary.
   - *Example Condition*: `lambda s, f: s.load_level == f['STATE_LOAD_HIGH'] and s.battery_level == f['STATE_BATTERY_CRITICAL'] and s.solar_output == f['STATE_SOLAR_NONE']`.
   - If the condition is False, it skips to the next rule.
   - If True, it triggers. An audit log notes exactly which rule fired.
4. **Decision Output**: The engine returns a `RoutingDecision` (which contains the action string, the rule ID, and a human-readable explanation) back to the Streamlit dashboard, alongside a trace log of which rules it checked.

---

## Running the Project

### Prerequisites
You need Python 3 installed and the Streamlit package.
```bash
pip install streamlit
```

### Starting the Server
Navigate to the root directory `EcoRoute/` and run:
```bash
streamlit run app.py
```

The application will launch on your localhost (usually `http://localhost:8501`).

### Using the Dashboard
1. The **left sidebar** is your Simulator Panel. Adjust the time, electrical stats, and weather conditions.
2. The **top kpi blocks** display the current crisp telemetry values mimicking real physical sensors.
3. Click the bright green **Synthesize Energy Route** button.
4. The system will evaluate your telemetry. Check the **Fuzzification Variables** tab to see how the engine interpreted your numbers into fuzzy states, and check the **Inference Kernel Trace** tab to see exactly what the inference engine did to reach its conclusion.

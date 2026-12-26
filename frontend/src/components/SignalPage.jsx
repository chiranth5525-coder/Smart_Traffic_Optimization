import { useEffect, useState } from "react";

import {
  Timer,
  BrainCircuit,
  LoaderCircle,
  Play,
  Pause,
  RotateCcw,
  CheckCircle,
  AlertTriangle
} from "lucide-react";

import { optimizeSignals } from "../services/api";


// ==========================================
// TRAFFIC LIGHT COLORS
// ==========================================

function getSignalColor(status) {
  switch (status) {
    case "Green":
      return "#16a34a";

    case "Yellow":
      return "#eab308";

    case "Red":
      return "#dc2626";

    default:
      return "#64748b";
  }
}


// ==========================================
// INDIVIDUAL TRAFFIC LIGHT
// ==========================================

function TrafficLight({ status }) {
  return (
    <div
      style={{
        background: "#111827",
        padding: "9px",
        borderRadius: "12px",
        display: "flex",
        flexDirection: "column",
        gap: "8px",
        width: "fit-content"
      }}
    >
      {["Red", "Yellow", "Green"].map((color) => (
        <div
          key={color}
          style={{
            width: "30px",
            height: "30px",
            borderRadius: "50%",
            background:
              status === color
                ? getSignalColor(color)
                : "#374151",
            boxShadow:
              status === color
                ? `0 0 14px ${getSignalColor(color)}`
                : "none"
          }}
        />
      ))}
    </div>
  );
}


// ==========================================
// SIGNAL SIMULATION
// ==========================================

function SignalSimulation({ plan }) {

  const [elapsed, setElapsed] = useState(0);

  const [running, setRunning] = useState(false);

  const phases = plan.phases || [];

  const cycleTime = plan.cycle_time || 90;


  useEffect(() => {

    if (!running) {
      return;
    }

    const interval = setInterval(() => {

      setElapsed(
        (previous) => (previous + 1) % cycleTime
      );

    }, 1000);

    return () => clearInterval(interval);

  }, [running, cycleTime]);


  let accumulated = 0;

  let activePhase = phases[0];

  let remaining = activePhase?.duration || 0;


  for (const phase of phases) {

    const end = accumulated + phase.duration;

    if (elapsed < end) {

      activePhase = phase;

      remaining = end - elapsed;

      break;
    }

    accumulated = end;
  }


  const nsStatus =
    activePhase?.north_south || "Red";

  const ewStatus =
    activePhase?.east_west || "Red";


  return (
    <div className="panel">

      <h2>Traffic signal simulation</h2>

      <p
        className="muted"
        style={{ margin: "10px 0 20px" }}
      >
        Visual demonstration of the optimized
        traffic signal cycle.
      </p>


      {/* Intersection visualization */}

      <div
        style={{
          position: "relative",
          height: "420px",
          maxWidth: "700px",
          margin: "auto",
          overflow: "hidden",
          borderRadius: "15px",
          background: "#dce9dd"
        }}
      >

        {/* North-South road */}

        <div
          style={{
            position: "absolute",
            top: 0,
            bottom: 0,
            left: "36%",
            width: "28%",
            background: "#475569"
          }}
        />


        {/* East-West road */}

        <div
          style={{
            position: "absolute",
            top: "34%",
            height: "32%",
            left: 0,
            right: 0,
            background: "#475569"
          }}
        />


        {/* North lane marking */}

        <div
          style={{
            position: "absolute",
            top: 0,
            height: "34%",
            left: "50%",
            borderLeft: "3px dashed #ffffff"
          }}
        />


        {/* South lane marking */}

        <div
          style={{
            position: "absolute",
            bottom: 0,
            height: "34%",
            left: "50%",
            borderLeft: "3px dashed #ffffff"
          }}
        />


        {/* West lane marking */}

        <div
          style={{
            position: "absolute",
            top: "50%",
            left: 0,
            width: "36%",
            borderTop: "3px dashed #ffffff"
          }}
        />


        {/* East lane marking */}

        <div
          style={{
            position: "absolute",
            top: "50%",
            right: 0,
            width: "36%",
            borderTop: "3px dashed #ffffff"
          }}
        />


        {/* North signal */}

        <div
          style={{
            position: "absolute",
            top: "3%",
            left: "66%"
          }}
        >
          <TrafficLight status={nsStatus} />
        </div>


        {/* South signal */}

        <div
          style={{
            position: "absolute",
            bottom: "3%",
            right: "66%"
          }}
        >
          <TrafficLight status={nsStatus} />
        </div>


        {/* West signal */}

        <div
          style={{
            position: "absolute",
            top: "3%",
            right: "66%"
          }}
        >
          <TrafficLight status={ewStatus} />
        </div>


        {/* East signal */}

        <div
          style={{
            position: "absolute",
            bottom: "3%",
            left: "66%"
          }}
        >
          <TrafficLight status={ewStatus} />
        </div>


        {/* Direction labels */}

        <strong
          style={{
            position: "absolute",
            top: "12px",
            left: "48%",
            color: "#ffffff"
          }}
        >
          N
        </strong>

        <strong
          style={{
            position: "absolute",
            bottom: "12px",
            left: "48%",
            color: "#ffffff"
          }}
        >
          S
        </strong>

        <strong
          style={{
            position: "absolute",
            left: "12px",
            top: "43%",
            color: "#ffffff"
          }}
        >
          W
        </strong>

        <strong
          style={{
            position: "absolute",
            right: "12px",
            top: "43%",
            color: "#ffffff"
          }}
        >
          E
        </strong>


        {/* Signal countdown */}

        <div
          style={{
            position: "absolute",
            top: "50%",
            left: "50%",
            transform: "translate(-50%, -50%)",
            background: "#111827",
            color: "#ffffff",
            borderRadius: "12px",
            padding: "12px 20px",
            textAlign: "center"
          }}
        >

          <p style={{ fontSize: "12px" }}>
            PHASE {activePhase?.phase || 1}
          </p>

          <h1>{remaining}s</h1>

        </div>

      </div>


      {/* Current signal status */}

      <div
        className="metric-grid"
        style={{ marginTop: "22px" }}
      >

        <div className="metric-card">

          <p className="muted">
            North–South signal
          </p>

          <h2
            style={{
              color: getSignalColor(nsStatus)
            }}
          >
            {nsStatus}
          </h2>

        </div>


        <div className="metric-card">

          <p className="muted">
            East–West signal
          </p>

          <h2
            style={{
              color: getSignalColor(ewStatus)
            }}
          >
            {ewStatus}
          </h2>

        </div>


        <div className="metric-card">

          <p className="muted">
            Elapsed time
          </p>

          <h2>{elapsed} sec</h2>

        </div>


        <div className="metric-card">

          <p className="muted">
            Cycle duration
          </p>

          <h2>{cycleTime} sec</h2>

        </div>

      </div>


      {/* Cycle progress */}

      <div
        style={{
          height: "12px",
          borderRadius: "10px",
          background: "#e2e8f0",
          overflow: "hidden",
          marginTop: "20px"
        }}
      >

        <div
          style={{
            height: "100%",
            width: `${elapsed / cycleTime * 100}%`,
            background: "#2563eb",
            transition: "width 0.3s"
          }}
        />

      </div>


      {/* Simulation controls */}

      <div
        style={{
          display: "flex",
          justifyContent: "center",
          flexWrap: "wrap",
          gap: "12px",
          marginTop: "22px"
        }}
      >

        <button
          className="primary-button"
          onClick={() => setRunning(!running)}
        >

          {running ? (
            <Pause size={18} />
          ) : (
            <Play size={18} />
          )}

          {running
            ? "Pause Simulation"
            : "Start Simulation"}

        </button>


        <button
          className="primary-button"
          style={{ background: "#64748b" }}
          onClick={() => {
            setRunning(false);
            setElapsed(0);
          }}
        >

          <RotateCcw size={18} />

          Reset

        </button>

      </div>

      <p className="source-note">
        This animation demonstrates signal phases only.
        It does not simulate individual vehicle movement
        or control physical traffic lights.
      </p>

    </div>
  );
}


// ==========================================
// SIGNAL PHASE TABLE
// ==========================================

function SignalPhaseTable({ phases = [] }) {

  const cellStyle = {
    padding: "15px",
    textAlign: "left",
    borderBottom: "1px solid #e2e8f0"
  };


  return (
    <div className="panel">

      <h2>Optimized signal phase sequence</h2>

      <div
        style={{
          overflowX: "auto",
          marginTop: "20px"
        }}
      >

        <table
          style={{
            width: "100%",
            minWidth: "500px",
            borderCollapse: "collapse"
          }}
        >

          <thead style={{ background: "#f4f7fb" }}>

            <tr>

              <th style={cellStyle}>Phase</th>

              <th style={cellStyle}>
                North–South
              </th>

              <th style={cellStyle}>
                East–West
              </th>

              <th style={cellStyle}>Duration</th>

            </tr>

          </thead>


          <tbody>

            {phases.map((phase) => (

              <tr key={phase.phase}>

                <td style={cellStyle}>
                  Phase {phase.phase}
                </td>


                <td style={cellStyle}>

                  <strong
                    style={{
                      color: getSignalColor(
                        phase.north_south
                      )
                    }}
                  >
                    ● {phase.north_south}
                  </strong>

                </td>


                <td style={cellStyle}>

                  <strong
                    style={{
                      color: getSignalColor(
                        phase.east_west
                      )
                    }}
                  >
                    ● {phase.east_west}
                  </strong>

                </td>


                <td style={cellStyle}>
                  {phase.duration} sec
                </td>

              </tr>

            ))}

          </tbody>

        </table>

      </div>

    </div>
  );
}


// ==========================================
// MAIN SIGNAL OPTIMIZATION PAGE
// ==========================================

function SignalPage() {

  const [intersection, setIntersection] =
    useState("Simulated Intersection");

  const [nsDemand, setNsDemand] =
    useState("55");

  const [ewDemand, setEwDemand] =
    useState("15");

  const [result, setResult] = useState(null);

  const [loading, setLoading] = useState(false);

  const [error, setError] = useState("");

  const [simulationKey, setSimulationKey] =
    useState(0);


  async function handleOptimize(event) {

    event.preventDefault();

    setError("");

    setResult(null);

    const ns = Number(nsDemand);

    const ew = Number(ewDemand);


    if (
      nsDemand.trim() === "" ||
      ewDemand.trim() === "" ||
      !Number.isFinite(ns) ||
      !Number.isFinite(ew) ||
      ns < 0 ||
      ew < 0 ||
      ns > 1000 ||
      ew > 1000
    ) {

      setError(
        "Enter valid vehicle demand between 0 and 1000."
      );

      return;
    }


    setLoading(true);

    try {

      const data = await optimizeSignals({

        intersection_name:
          intersection.trim() ||
          "Simulated Intersection",

        north_south_demand: ns,

        east_west_demand: ew

      });


      if (!data?.signal_plan) {

        throw new Error(
          "The backend did not return a signal plan."
        );

      }

      setResult(data);

      setSimulationKey(
        (previous) => previous + 1
      );

    } catch (err) {

      const detail = err.response?.data?.detail;

      setError(
        typeof detail === "string"
          ? detail
          : "Signal optimization failed. Check the backend and try again."
      );

    } finally {

      setLoading(false);

    }

  }


  const plan = result?.signal_plan;


  const inputStyle = {

    width: "100%",

    padding: "13px",

    border: "1px solid #dbe2ea",

    borderRadius: "9px",

    background: "#ffffff",

    marginTop: "8px",

    color: "#172033"

  };


  return (
    <div>

      {/* Page heading */}

      <div className="panel">

        <h1>Signal Optimization</h1>

        <p
          className="muted"
          style={{
            marginTop: "10px",
            lineHeight: 1.7
          }}
        >
          Optimize adaptive traffic signal timings
          using a Genetic Algorithm and mathematical
          traffic simulation.
        </p>

      </div>


      {/* Optimization input */}

      <div className="panel">

        <h2>Intersection configuration</h2>

        <form
          onSubmit={handleOptimize}
          style={{ marginTop: "22px" }}
        >

          <label className="field-label">

            Intersection name

            <input
              type="text"
              value={intersection}
              onChange={(event) =>
                setIntersection(event.target.value)
              }
              style={inputStyle}
              placeholder="Enter intersection name"
              disabled={loading}
            />

          </label>


          <div
            style={{
              display: "grid",
              gridTemplateColumns:
                "repeat(auto-fit, minmax(220px, 1fr))",
              gap: "20px",
              marginTop: "20px"
            }}
          >

            <label className="field-label">

              North–South vehicle demand

              <input
                type="number"
                min="0"
                max="1000"
                step="any"
                required
                value={nsDemand}
                onChange={(event) =>
                  setNsDemand(event.target.value)
                }
                style={inputStyle}
                disabled={loading}
              />

              <p
                className="muted"
                style={{
                  marginTop: "8px",
                  fontSize: "13px"
                }}
              >
                Expected vehicles per 90-second cycle
              </p>

            </label>


            <label className="field-label">

              East–West vehicle demand

              <input
                type="number"
                min="0"
                max="1000"
                step="any"
                required
                value={ewDemand}
                onChange={(event) =>
                  setEwDemand(event.target.value)
                }
                style={inputStyle}
                disabled={loading}
              />

              <p
                className="muted"
                style={{
                  marginTop: "8px",
                  fontSize: "13px"
                }}
              >
                Expected vehicles per 90-second cycle
              </p>

            </label>

          </div>


          <div
            className="info-message"
            style={{ marginTop: "20px" }}
          >

            <AlertTriangle size={19} />

            Vehicle demand is a simulated input,
            not a measured live vehicle count.

          </div>


          <button
            type="submit"
            className="primary-button"
            disabled={loading}
            style={{ marginTop: "20px" }}
          >

            {loading ? (

              <LoaderCircle
                size={20}
                className="spin"
              />

            ) : (

              <BrainCircuit size={20} />

            )}

            {loading
              ? "Optimizing Signals..."
              : "Optimize Signals"}

          </button>

        </form>

      </div>


      {error && (

        <div className="error-message">

          {error}

        </div>

      )}


      {/* Optimized result */}

      {plan && (

        <>

          <div className="panel">

            <div
              style={{
                display: "flex",
                alignItems: "center",
                gap: "10px"
              }}
            >

              <CheckCircle
                size={25}
                color="#16a34a"
              />

              <h2>Optimization completed</h2>

            </div>


            <p
              className="muted"
              style={{ marginTop: "12px" }}
            >
              {result.intersection_name}
              {" — Genetic Algorithm"}
            </p>


            <div
              className="metric-grid"
              style={{ marginTop: "22px" }}
            >

              <div className="metric-card">

                <Timer
                  size={23}
                  color="#16a34a"
                />

                <p className="muted">
                  North–South green
                </p>

                <h2 style={{ color: "#16a34a" }}>

                  {plan.north_south_green} sec

                </h2>

              </div>


              <div className="metric-card">

                <Timer
                  size={23}
                  color="#16a34a"
                />

                <p className="muted">
                  East–West green
                </p>

                <h2 style={{ color: "#16a34a" }}>

                  {plan.east_west_green} sec

                </h2>

              </div>


              <div className="metric-card">

                <Timer
                  size={23}
                  color="#eab308"
                />

                <p className="muted">
                  Yellow per phase
                </p>

                <h2>{plan.yellow_time} sec</h2>

              </div>


              <div className="metric-card">

                <Timer
                  size={23}
                  color="#2563eb"
                />

                <p className="muted">
                  Total cycle time
                </p>

                <h2>{plan.cycle_time} sec</h2>

              </div>

            </div>


            <div
              style={{
                marginTop: "22px",
                display: "flex",
                alignItems: "center",
                gap: "9px",
                color:
                  plan.constraints_passed
                    ? "#16a34a"
                    : "#dc2626"
              }}
            >

              {plan.constraints_passed ? (
                <CheckCircle size={20} />
              ) : (
                <AlertTriangle size={20} />
              )}

              <strong>

                {plan.constraints_passed
                  ? "Simulation timing constraints satisfied"
                  : "Timing constraint validation failed"}

              </strong>

            </div>

          </div>


          {/* Animated traffic lights */}

          <SignalSimulation
            key={simulationKey}
            plan={plan}
          />


          {/* Phase sequence */}

          <SignalPhaseTable
            phases={plan.phases}
          />


          {/* Simulation information */}

          <div className="panel">

            <h3>Simulation information</h3>

            <p
              className="muted"
              style={{
                marginTop: "12px",
                lineHeight: 1.8
              }}
            >
              The Genetic Algorithm determines
              green signal durations based on the
              supplied directional vehicle demand.
              Yellow and all-red intervals are
              included in the 90-second cycle.
            </p>

            <p
              className="source-note"
              style={{ marginTop: "12px" }}
            >

              {result.warning ||
                "Mathematical simulation only. No real-world traffic signal control."}

            </p>

          </div>

        </>

      )}

    </div>
  );
}

export default SignalPage;
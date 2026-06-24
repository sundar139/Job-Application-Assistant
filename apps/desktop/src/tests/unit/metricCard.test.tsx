import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { MetricGrid } from "../../components/dashboard/MetricGrid";
import { MetricCard } from "../../components/dashboard/MetricCard";
import { QUALITY_METRIC_NAMES, type QualityMetric, type QualityMetricSet } from "../../types/metrics";

function metric(overrides: Partial<QualityMetric>): QualityMetric {
  return {
    name: "jd_parsing_accuracy",
    value: 90,
    unit: "percent",
    sample_size: 10,
    available: true,
    warning: null,
    ...overrides,
  };
}

function fullSet(): QualityMetricSet {
  const set: QualityMetricSet = {};
  for (const name of QUALITY_METRIC_NAMES) {
    set[name] = metric({ name, value: 75, sample_size: 5, available: true });
  }
  return set;
}

describe("MetricCard", () => {
  it("renders an available metric value", () => {
    render(<MetricCard metric={metric({ value: 90, unit: "percent" })} />);
    expect(screen.getByText("90%")).toBeInTheDocument();
  });

  it("shows Not enough data for unavailable metrics", () => {
    render(
      <MetricCard
        metric={metric({ value: null, available: false, warning: "Needs more runs" })}
      />,
    );
    expect(screen.getByText("Not enough data")).toBeInTheDocument();
    expect(screen.getByText("Needs more runs")).toBeInTheDocument();
  });
});

describe("MetricGrid", () => {
  it("renders all 15 metric cards", () => {
    render(<MetricGrid quality={fullSet()} />);
    const cards = screen.getAllByLabelText(/^Metric /);
    expect(cards).toHaveLength(15);
  });
});

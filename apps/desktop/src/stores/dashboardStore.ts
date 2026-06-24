import { create } from "zustand";

import type { DashboardFilter, DashboardSnapshot } from "../types/dashboard";

type DashboardStoreState = {
  snapshot: DashboardSnapshot | null;
  filters: DashboardFilter;
  loading: boolean;
  error: string | null;
  setSnapshot: (snapshot: DashboardSnapshot | null) => void;
  setFilters: (filters: DashboardFilter) => void;
  updateFilter: (key: keyof DashboardFilter, value: string | null) => void;
  resetFilters: () => void;
  setLoading: (loading: boolean) => void;
  setError: (error: string | null) => void;
};

const EMPTY_FILTERS: DashboardFilter = {};

export const useDashboardStore = create<DashboardStoreState>((set) => ({
  snapshot: null,
  filters: { ...EMPTY_FILTERS },
  loading: false,
  error: null,
  setSnapshot: (snapshot) => set(() => ({ snapshot })),
  setFilters: (filters) => set(() => ({ filters })),
  updateFilter: (key, value) =>
    set((state) => ({
      filters: { ...state.filters, [key]: value || undefined },
    })),
  resetFilters: () => set(() => ({ filters: { ...EMPTY_FILTERS } })),
  setLoading: (loading) => set(() => ({ loading })),
  setError: (error) => set(() => ({ error })),
}));

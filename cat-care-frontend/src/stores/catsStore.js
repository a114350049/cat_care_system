import { create } from 'zustand';

export const useCatsStore = create((set) => ({
  // 狀態
  cats: [],
  selectedCat: null,
  loading: false,
  error: null,

  // 動作
  setCats: (cats) => set({ cats }),

  setSelectedCat: (cat) => set({ selectedCat: cat }),

  addCat: (cat) => set((state) => ({ cats: [...state.cats, cat] })),

  updateCat: (catId, updatedData) =>
    set((state) => ({
      cats: state.cats.map((cat) =>
        cat.id === catId ? { ...cat, ...updatedData } : cat
      ),
      selectedCat:
        state.selectedCat?.id === catId
          ? { ...state.selectedCat, ...updatedData }
          : state.selectedCat,
    })),

  deleteCat: (catId) =>
    set((state) => ({
      cats: state.cats.filter((cat) => cat.id !== catId),
      selectedCat: state.selectedCat?.id === catId ? null : state.selectedCat,
    })),

  setLoading: (loading) => set({ loading }),

  setError: (error) => set({ error }),

  clearError: () => set({ error: null }),
}));

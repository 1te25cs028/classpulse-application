import { createContext, useCallback, useContext, useMemo, useState } from "react";

const ToastContext = createContext(() => {});

export function ToastProvider({ children }) {
  const [toast, setToast] = useState(null);
  const showToast = useCallback((message, kind = "success") => {
    setToast({ message, kind });
    window.setTimeout(() => setToast(null), 3500);
  }, []);
  const value = useMemo(() => showToast, [showToast]);
  return (
    <ToastContext.Provider value={value}>
      {children}
      {toast && <div className={`toast toast--${toast.kind}`} role={toast.kind === "error" ? "alert" : "status"}>{toast.message}</div>}
    </ToastContext.Provider>
  );
}

export const useToast = () => useContext(ToastContext);

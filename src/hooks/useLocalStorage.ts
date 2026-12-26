import { useState, useEffect, useRef, useCallback } from 'react';

export function useLocalStorage<T>(key: string, initialValue: T): [T, (value: T | ((prev: T) => T)) => void] {
  const [storedValue, setStoredValue] = useState<T>(initialValue);
  // 永遠指向最新值，讓 functional update 不會拿到過期的 closure
  const latest = useRef(storedValue);

  useEffect(() => {
    try {
      const item = window.localStorage.getItem(key);
      if (item) {
        latest.current = JSON.parse(item);
        setStoredValue(latest.current);
      }
    } catch (error) {
      console.error(`Error loading ${key} from localStorage:`, error);
    }
  }, [key]);

  const setValue = useCallback((value: T | ((prev: T) => T)) => {
    try {
      latest.current = value instanceof Function ? value(latest.current) : value;
      setStoredValue(latest.current);
      window.localStorage.setItem(key, JSON.stringify(latest.current));
    } catch (error) {
      console.error(`Error saving ${key} to localStorage:`, error);
    }
  }, [key]);

  useEffect(() => {
    const handleStorageChange = (e: StorageEvent) => {
      if (e.key === key && e.newValue) {
        try {
          latest.current = JSON.parse(e.newValue);
          setStoredValue(latest.current);
        } catch (error) {
          console.error(`Error reading ${key} from another tab:`, error);
        }
      }
    };

    window.addEventListener('storage', handleStorageChange);
    return () => window.removeEventListener('storage', handleStorageChange);
  }, [key]);

  return [storedValue, setValue];
}

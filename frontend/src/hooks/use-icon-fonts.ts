import { useEffect, useState } from 'react';
import * as Font from 'expo-font';
import { Ionicons } from '@expo/vector-icons';

export function useIconFonts() {
  const [loaded, setLoaded] = useState(false);
  const [error, setError] = useState<Error | null>(null);

  useEffect(() => {
    // Always set loaded to true after a short delay to prevent blocking
    const timer = setTimeout(() => {
      setLoaded(true);
    }, 100);

    Font.loadAsync({
      ...Ionicons.font,
    })
      .then(() => {
        clearTimeout(timer);
        setLoaded(true);
      })
      .catch((err) => {
        console.error('Font loading error:', err);
        // Still set loaded to true to not block the app
        setError(err);
        clearTimeout(timer);
        setLoaded(true);
      });

    return () => clearTimeout(timer);
  }, []);

  return [loaded, error] as const;
}
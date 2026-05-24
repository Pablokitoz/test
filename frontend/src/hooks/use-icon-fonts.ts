import { useEffect, useState } from 'react';
import * as Font from 'expo-font';
import { Ionicons } from '@expo/vector-icons';

export function useIconFonts() {
  const [loaded, setLoaded] = useState(false);
  const [error, setError] = useState<Error | null>(null);

  useEffect(() => {
    Font.loadAsync({
      ...Ionicons.font,
    })
      .then(() => setLoaded(true))
      .catch((err) => {
        console.error('Font loading error:', err);
        setError(err);
      });
  }, []);

  return [loaded, error] as const;
}
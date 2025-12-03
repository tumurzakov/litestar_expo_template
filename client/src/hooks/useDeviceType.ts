import { useState, useEffect } from 'react';
import { Platform, Dimensions, ScaledSize } from 'react-native';

export type DeviceType = 'web' | 'mobile';

const BREAKPOINT = 768; // Минимальная ширина для desktop

export function useDeviceType(): DeviceType {
  const [deviceType, setDeviceType] = useState<DeviceType>(() => {
    if (Platform.OS === 'web') {
      const { width } = Dimensions.get('window');
      return width >= BREAKPOINT ? 'web' : 'mobile';
    }
    return 'mobile';
  });

  useEffect(() => {
    if (Platform.OS === 'web') {
      const subscription = Dimensions.addEventListener(
        'change',
        ({ window }: { window: ScaledSize }) => {
          setDeviceType(window.width >= BREAKPOINT ? 'web' : 'mobile');
        }
      );
      return () => subscription?.remove();
    }
  }, []);

  return deviceType;
}


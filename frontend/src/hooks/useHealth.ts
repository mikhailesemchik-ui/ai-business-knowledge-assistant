/**
 * Health check React Query hook
 */

import { useQuery } from "@tanstack/react-query";
import { healthAPI } from "../api";

export const useHealth = () => {
  return useQuery({
    queryKey: ["health"],
    queryFn: () => healthAPI.check(),
    refetchInterval: 30000, // Check every 30 seconds
    retry: 3,
  });
};

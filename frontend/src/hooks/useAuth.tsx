import {
  createContext,
  useContext,
  useState,
  useCallback,
  useEffect,
  type ReactNode,
} from "react";
import { apiRequest, ensureCsrfCookie, setAccessToken, setUnauthorizedHandler } from "@/api/client";
import type { User } from "@/types/auth";

export type LoginStepResult =
  | { status: "authenticated" }
  | { status: "totp_required" | "totp_setup_required"; challenge_token: string };

export interface TotpSetupPayload {
  secret: string;
  otpauth_uri: string;
  qr_svg: string;
}

interface LoginResponse {
  access?: string;
  user?: User;
  totp_required?: boolean;
  totp_setup_required?: boolean;
  challenge_token?: string;
}

interface AuthContextValue {
  user: User | null;
  isAuthenticated: boolean;
  initializing: boolean;
  hasPermission: (perm: string) => boolean;
  login: (email: string, password: string) => Promise<LoginStepResult>;
  verifyTotpLogin: (challengeToken: string, code: string) => Promise<void>;
  initTotpSetup: (challengeToken?: string) => Promise<TotpSetupPayload>;
  confirmTotpSetup: (code: string, challengeToken?: string) => Promise<void>;
  disableTotp: (password: string, code: string) => Promise<void>;
  logout: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [initializing, setInitializing] = useState(true);

  useEffect(() => {
    setUnauthorizedHandler(() => {
      setAccessToken(null);
      setUser(null);
    });
    return () => setUnauthorizedHandler(null);
  }, []);

  useEffect(() => {
    let active = true;
    (async () => {
      try {
        await ensureCsrfCookie();
        const refreshed = await apiRequest<{ access: string }>("/auth/refresh/", {
          method: "POST",
          body: JSON.stringify({}),
        });
        if (!active) return;
        setAccessToken(refreshed.access);
        const me = await apiRequest<User>("/auth/me/");
        if (active) setUser(me);
      } catch {
        setAccessToken(null);
      } finally {
        if (active) setInitializing(false);
      }
    })();
    return () => {
      active = false;
    };
  }, []);

  const login = useCallback(async (email: string, password: string): Promise<LoginStepResult> => {
    await ensureCsrfCookie();
    const res = await apiRequest<LoginResponse>("/auth/login/", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    });
    if (res.totp_required && res.challenge_token) {
      return { status: "totp_required", challenge_token: res.challenge_token };
    }
    if (res.totp_setup_required && res.challenge_token) {
      return { status: "totp_setup_required", challenge_token: res.challenge_token };
    }
    if (res.access && res.user) {
      setAccessToken(res.access);
      setUser(res.user);
    }
    return { status: "authenticated" };
  }, []);

  const verifyTotpLogin = useCallback(async (challengeToken: string, code: string) => {
    await ensureCsrfCookie();
    const res = await apiRequest<{ access: string; user: User }>("/auth/totp/verify-login/", {
      method: "POST",
      body: JSON.stringify({ challenge_token: challengeToken, code }),
    });
    setAccessToken(res.access);
    setUser(res.user);
  }, []);

  const initTotpSetup = useCallback(async (challengeToken?: string) => {
    await ensureCsrfCookie();
    return apiRequest<TotpSetupPayload>("/auth/totp/setup/", {
      method: "POST",
      body: JSON.stringify(challengeToken ? { challenge_token: challengeToken } : {}),
    });
  }, []);

  const confirmTotpSetup = useCallback(async (code: string, challengeToken?: string) => {
    await ensureCsrfCookie();
    const res = await apiRequest<{ access?: string; user: User }>("/auth/totp/confirm/", {
      method: "POST",
      body: JSON.stringify(
        challengeToken ? { code, challenge_token: challengeToken } : { code },
      ),
    });
    if (res.access) {
      setAccessToken(res.access);
    }
    setUser(res.user);
  }, []);

  const disableTotp = useCallback(async (password: string, code: string) => {
    await ensureCsrfCookie();
    const res = await apiRequest<{ user: User }>("/auth/totp/disable/", {
      method: "POST",
      body: JSON.stringify({ password, code }),
    });
    setUser(res.user);
  }, []);

  const logout = useCallback(async () => {
    try {
      await ensureCsrfCookie();
      await apiRequest<void>("/auth/logout/", {
        method: "POST",
        body: JSON.stringify({}),
      });
    } finally {
      setAccessToken(null);
      setUser(null);
    }
  }, []);

  const hasPermission = useCallback(
    (perm: string) => {
      if (!user) return false;
      if (user.role === "OWNER") return true;
      const perms = (user as User & { permissions?: string[] }).permissions ?? [];
      return perms.includes("*") || perms.includes(perm);
    },
    [user],
  );

  return (
    <AuthContext.Provider
      value={{
        user,
        isAuthenticated: Boolean(user),
        initializing,
        hasPermission,
        login,
        verifyTotpLogin,
        initTotpSetup,
        confirmTotpSetup,
        disableTotp,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used inside AuthProvider");
  return ctx;
}

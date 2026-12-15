import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, it, expect, vi, beforeEach } from "vitest";
import { LoginPage } from "./LoginPage";
import { AuthProvider } from "@/hooks/useAuth";

describe("LoginPage", () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  it("renders email and password inputs and submit button", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValue(
      new Response(JSON.stringify({ detail: "No cookie" }), { status: 401 }),
    );

    render(
      <MemoryRouter>
        <AuthProvider>
          <LoginPage />
        </AuthProvider>
      </MemoryRouter>,
    );

    expect(screen.getByLabelText(/email/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/password/i)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /sign in/i })).toBeInTheDocument();
  });

  it("displays an error alert when login fails", async () => {
    const fetchSpy = vi
      .spyOn(globalThis, "fetch")
      .mockResolvedValueOnce(new Response(JSON.stringify({ detail: "CSRF" }), { status: 200 }))
      .mockResolvedValueOnce(new Response(JSON.stringify({ detail: "No refresh" }), { status: 401 }))
      .mockResolvedValueOnce(new Response(JSON.stringify({ detail: "CSRF" }), { status: 200 }))
      .mockResolvedValueOnce(
        new Response(JSON.stringify({ detail: "Invalid credentials or inactive account." }), {
          status: 401,
          headers: { "Content-Type": "application/json" },
        }),
      );

    render(
      <MemoryRouter>
        <AuthProvider>
          <LoginPage />
        </AuthProvider>
      </MemoryRouter>,
    );

    fireEvent.change(screen.getByLabelText(/email/i), {
      target: { value: "owner@growwera.test" },
    });
    fireEvent.change(screen.getByLabelText(/password/i), {
      target: { value: "WrongPassword123" },
    });
    fireEvent.click(screen.getByRole("button", { name: /sign in/i }));

    await waitFor(() => {
      expect(screen.getByRole("alert")).toHaveTextContent(
        "Invalid credentials or inactive account.",
      );
    });
    expect(fetchSpy).toHaveBeenCalled();
  });

  it("prompts for TOTP code when login returns totp_required", async () => {
    vi.spyOn(globalThis, "fetch")
      .mockResolvedValueOnce(new Response(JSON.stringify({ detail: "CSRF" }), { status: 200 }))
      .mockResolvedValueOnce(new Response(JSON.stringify({ detail: "No refresh" }), { status: 401 }))
      .mockResolvedValueOnce(new Response(JSON.stringify({ detail: "CSRF" }), { status: 200 }))
      .mockResolvedValueOnce(
        new Response(
          JSON.stringify({ totp_required: true, challenge_token: "signed-token" }),
          { status: 200, headers: { "Content-Type": "application/json" } },
        ),
      );

    render(
      <MemoryRouter>
        <AuthProvider>
          <LoginPage />
        </AuthProvider>
      </MemoryRouter>,
    );

    fireEvent.change(screen.getByLabelText(/email/i), {
      target: { value: "owner@growwera.test" },
    });
    fireEvent.change(screen.getByLabelText(/password/i), {
      target: { value: "StrongPassword123!" },
    });
    fireEvent.click(screen.getByRole("button", { name: /sign in/i }));

    await waitFor(() => {
      expect(screen.getByLabelText(/authenticator code/i)).toBeInTheDocument();
    });
    expect(screen.getByRole("button", { name: /verify & sign in/i })).toBeInTheDocument();
  });
});

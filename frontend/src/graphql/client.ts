import { getAccessToken, getCsrfToken, refreshAccessToken, ApiError } from "@/api/client";

const GRAPHQL_URL = import.meta.env.VITE_GRAPHQL_URL ?? "/graphql/";

function buildHeaders(): Record<string, string> {
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
  };
  const token = getAccessToken();
  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }
  const csrf = getCsrfToken();
  if (csrf) {
    headers["X-CSRFToken"] = csrf;
  }
  return headers;
}

export async function graphqlRequest<T>(
  query: string,
  variables?: Record<string, unknown>,
): Promise<T> {
  let response = await fetch(GRAPHQL_URL, {
    method: "POST",
    credentials: "include",
    headers: buildHeaders(),
    body: JSON.stringify({ query, variables }),
  });

  if (response.status === 401 && getAccessToken()) {
    const nextToken = await refreshAccessToken();
    if (nextToken) {
      response = await fetch(GRAPHQL_URL, {
        method: "POST",
        credentials: "include",
        headers: buildHeaders(),
        body: JSON.stringify({ query, variables }),
      });
    }
  }

  const payload = await response.json();
  if (!response.ok || payload.errors?.length) {
    throw new ApiError(
      response.status,
      payload.errors?.[0]?.message ?? "GraphQL request failed",
      payload.errors,
    );
  }
  return payload.data as T;
}

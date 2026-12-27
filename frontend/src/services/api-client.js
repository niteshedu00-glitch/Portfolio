async function request(path, options = {}) {
  const response = await fetch(`/api${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...options.headers,
    },
    ...options,
  });

  if (!response.ok) {
    const body = await response.json().catch(() => null);
    const detail = body?.detail;
    const message = Array.isArray(detail)
      ? detail
          .map((issue) => {
            const field = issue.loc?.[issue.loc.length - 1];
            return `${field ? `${field}: ` : ""}${issue.msg}`;
          })
          .join("; ")
      : typeof detail === "string"
        ? detail
        : `Request failed (${response.status})`;
    const error = new Error(
      message,
    );
    error.status = response.status;
    throw error;
  }

  return response.json();
}

export const portfolioApi = {
  getProjects: () => request("/projects"),
  getExperience: () => request("/experience"),
  getSkills: () => request("/skills"),
  sendContact: (payload) =>
    request("/contact", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
};

export const adminApi = {
  getSession: () => request("/admin/session"),
  login: (payload) =>
    request("/admin/login", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  logout: () =>
    request("/admin/logout", {
      method: "POST",
      body: JSON.stringify({}),
    }),
  list: (section) => request(`/admin/${section}`),
  create: (section, payload) =>
    request(`/admin/${section}`, {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  update: (section, id, payload) =>
    request(`/admin/${section}/${id}`, {
      method: "PUT",
      body: JSON.stringify(payload),
    }),
  remove: (section, id) =>
    request(`/admin/${section}/${id}`, { method: "DELETE" }),
};

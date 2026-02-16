/**
 * Fetch JSON data with query params
 * @param {string} url - Base API endpoint
 * @param {Object} params - Query parameters
 * @param {RequestInit} options - fetch options
 */
async function apiFetchWithParams(url, params = {}, options = {}) {
  const query = new URLSearchParams();

  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined && value !== null) {
      query.append(key, value);
    }
  });

  const fullUrl = query.toString()
    ? `${url}?${query.toString()}`
    : url;

  const res = await fetch(fullUrl, {
    headers: {
      "Content-Type": "application/json",
      ...options.headers,
    },
    ...options,
  });

  if (!res.ok) {
    throw new Error(`API error ${res.status}`);
  }

  return res.json();
}

/**
 * Get Authorization header from localStorage
 * Returns { Authorization: "Bearer ..." } or null if not logged in
 */
function getAuthHeader() {
  const sessionStr = localStorage.getItem("tokens");
  if (!sessionStr) return null;

  try {
    const session = JSON.parse(sessionStr);
    const accessToken = session.tokens?.access_token;
    if (!accessToken) return null;

    return {
      Authorization: `Bearer ${accessToken}`
    };
  } catch (err) {
    console.error("Invalid session in localStorage", err);
    return null;
  }
}

const api = {
  get: (url, params = {}, options = {}) =>
    apiFetchWithParams(url, params, {
      ...options,
      method: "GET",
      headers: {
        ...getAuthHeader(),
        ...options.headers
      }
    }),

  post: (url, data, options = {}) =>
    apiFetchWithParams(url, {}, {
      ...options,
      method: "POST",
      headers: {
        ...getAuthHeader(),
        ...options.headers
      },
      body: JSON.stringify(data)
    }),

  put: (url, data, options = {}) =>
    apiFetchWithParams(url, {}, {
      ...options,
      method: "PUT",
      headers: {
        ...getAuthHeader(),
        ...options.headers
      },
      body: JSON.stringify(data)
    }),

  patch: (url, data, options = {}) =>
    apiFetchWithParams(url, {}, {
      ...options,
      method: "PATCH",
      headers: {
        ...getAuthHeader(),
        ...options.headers
      },
      body: JSON.stringify(data)
    }),

  delete: (url, options = {}) =>
    apiFetchWithParams(url, {}, {
      ...options,
      method: "DELETE",
      headers: {
        ...getAuthHeader(),
        ...options.headers
      }
    })
};

// async function createPost() {
//   const authHeader = getAuthHeader();

//   const bodyData = {
//     title: "New Post",
//     content: "This is the post body",
//     published: true
//   };

//   return apiFetchWithParams(
//     "/api/posts",
//     {}, // no query params
//     {
//       method: "POST",
//       headers: {
//         ...authHeader
//       },
//       body: JSON.stringify(bodyData)
//     }
//   );
// }
// 🔎 What gets sent:
// POST /api/posts
// Headers:
//   Content-Type: application/json
//   Authorization: Bearer <token>

// Body:
// {
//   "title": "New Post",
//   "content": "This is the post body",
//   "published": true
// }
// 🟢 2️⃣ PUT – Replace Resource
// Used to fully replace a resource.

// Example: Replace post with ID 5
// async function updatePostPut(postId) {
//   const authHeader = getAuthHeader();

//   const bodyData = {
//     title: "Updated Title",
//     content: "Completely replaced content",
//     published: false
//   };

//   return apiFetchWithParams(
//     `/api/posts/${postId}`,
//     {},
//     {
//       method: "PUT",
//       headers: {
//         ...authHeader
//       },
//       body: JSON.stringify(bodyData)
//     }
//   );
// }
// 🔎 PUT replaces the entire object
// If your backend expects full object — this is correct.

// ---------------------------------------
// 🟡 3️⃣ PATCH – Partial Update
// Used to update specific fields only.

// Example: Update only the title
// ---------------------------------------
// async function updatePostPatch(postId) {
//   const authHeader = getAuthHeader();

//   const bodyData = {
//     title: "Only Title Changed"
//   };

//   return apiFetchWithParams(
//     `/api/posts/${postId}`,
//     {},
//     {
//       method: "PATCH",
//       headers: {
//         ...authHeader
//       },
//       body: JSON.stringify(bodyData)
//     }
//   );
// }
// 🔎 PATCH only modifies provided fields
// Backend keeps other fields unchanged.

// ---------------------------------------
// 🔴 4️⃣ DELETE – Remove Resource
// Used to delete a record.
// Example: Delete post
// ---------------------------------------
// async function deletePost(postId) {
//   const authHeader = getAuthHeader();

//   return apiFetchWithParams(
//     `/api/posts/${postId}`,
//     {},
//     {
//       method: "DELETE",
//       headers: {
//         ...authHeader
//       }
//     }
//   );
// }



// ---------------------------------------
// 🔎 DELETE usually has:
// No body
// Just Authorization header
// 🟣 Example With Query Params + PATCH
// ---------------------------------------
// async function patchWithParams(postId) {
//   const authHeader = getAuthHeader();

//   return apiFetchWithParams(
//     `/api/posts/${postId}`,
//     { notify: true }, // ?notify=true
//     {
//       method: "PATCH",
//       headers: {
//         ...authHeader
//       },
//       body: JSON.stringify({
//         published: true
//       })
//     }
//   );
// }
// ⚫ Clean Enterprise Pattern (Recommended)
// You can make small wrappers:
// const api = {
//   get: (url, params = {}, options = {}) =>
//     apiFetchWithParams(url, params, {
//       ...options,
//       method: "GET",
//       headers: {
//         ...getAuthHeader(),
//         ...options.headers
//       }
//     }),

//   post: (url, data, options = {}) =>
//     apiFetchWithParams(url, {}, {
//       ...options,
//       method: "POST",
//       headers: {
//         ...getAuthHeader(),
//         ...options.headers
//       },
//       body: JSON.stringify(data)
//     }),

//   put: (url, data, options = {}) =>
//     apiFetchWithParams(url, {}, {
//       ...options,
//       method: "PUT",
//       headers: {
//         ...getAuthHeader(),
//         ...options.headers
//       },
//       body: JSON.stringify(data)
//     }),

//   patch: (url, data, options = {}) =>
//     apiFetchWithParams(url, {}, {
//       ...options,
//       method: "PATCH",
//       headers: {
//         ...getAuthHeader(),
//         ...options.headers
//       },
//       body: JSON.stringify(data)
//     }),

//   delete: (url, options = {}) =>
//     apiFetchWithParams(url, {}, {
//       ...options,
//       method: "DELETE",
//       headers: {
//         ...getAuthHeader(),
//         ...options.headers
//       }
//     })
// };




// Then usage becomes very clean:
// await api.post("/api/posts", { title: "Test", content: "Body" });
// await api.put("/api/posts/5", { title: "Replace" });
// await api.patch("/api/posts/5", { published: true });
// await api.delete("/api/posts/5");
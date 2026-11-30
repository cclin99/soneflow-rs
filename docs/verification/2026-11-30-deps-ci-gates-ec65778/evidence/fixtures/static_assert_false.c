#ifdef _MSC_VER
#define SNF_JOIN_IMPL(a, b) a##b
#define SNF_JOIN(a, b) SNF_JOIN_IMPL(a, b)
#define SNF_STATIC_ASSERT(condition, message) \
    typedef char SNF_JOIN(snf_static_assert_, __LINE__)[(condition) ? 1 : -1]
#define SNF_ALIGNOF(type) __alignof(type)
#else
#define SNF_STATIC_ASSERT(condition, message) _Static_assert(condition, message)
#define SNF_ALIGNOF(type) _Alignof(type)
#endif

SNF_STATIC_ASSERT(1 == 2, "must fail");
int dummy(void) { return 0; }

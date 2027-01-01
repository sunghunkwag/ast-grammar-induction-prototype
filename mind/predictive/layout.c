/* Expose offsets of the private rule cache and its active source to the audit. */
#include "twin.h"
#include <stddef.h>
#include <stdio.h>
int main(void)
{
    printf("%zu %zu %zu\n",offsetof(Twin,private_rule[9]),sizeof(Rule),offsetof(Twin,b.live));
    return 0;
}

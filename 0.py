class Solution:
    def findDuplicate(self, nums: list[int]) -> int:
        n = len(nums)
        a = n * (n+1) / 2
        t = sum(nums)

        a2 = n * (n+1) * (2*n + 1) // 6
        t2 = sum(x*x for x in nums)

        diff1 = a - t #missing - duplicate
        diff2 = a2 - t2 #missing^2 - duplicate^2

        mpd = diff2 // diff1
        m = (mpd + diff1) // 2 #missing + duplicate + missing - duplicate = 2*missing
        d = int(mpd - m) #duplicate = missing - (missing - duplicate)

        return d

s = Solution()
print(s.findDuplicate([1,3,4,2,2]))
# Lane: the shopkeeper line test

- [x] narrative-designer narr-shop-line | timeout: 1500 -> 5:34 AM, built
- [x] critic critic-shop-line | after: narr-shop-line | timeout: 1500 -> 5:36 AM, approved
- [x] style-guide style-shop-line | after: critic-shop-line | timeout: 1500 -> 5:39 AM, approved
- [x] software-engineer sw-shop-line | after: style-shop-line | timeout: 1500 -> 5:41 AM, built
- [x] qa-tester qa-shop-line | after: sw-shop-line | timeout: 1500 -> 5:43 AM, approved

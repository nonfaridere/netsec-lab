if __name__ == "__main__":
    with open("dictionary.txt", "a") as f:
        for a in range(0,999999):
            f.write("Acme" + str(a).zfill(6) + "\n")



key = "Acme081731"
flag = "netsec{1a02d0a1f7df17aae7cb0002f0211df6}"
